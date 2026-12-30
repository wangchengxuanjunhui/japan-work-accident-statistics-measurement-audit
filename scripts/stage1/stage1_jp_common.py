# -*- coding: utf-8 -*-
"""Shared readers/parsers for the Japan MHLW work-accident stage-1 audit (no side effects)."""
import os, re, zipfile, warnings
import xml.etree.ElementTree as ET
import openpyxl, xlrd

warnings.filterwarnings("ignore")
BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "_cache")
RADAR = os.path.abspath(os.path.join(BASE, "..", "..", "round028_radar", "_cache_r28"))

NS = {"m": "http://purl.oclc.org/ooxml/spreadsheetml/main"}


def read_strict(path):
    """Read a strict-OOXML (ISO/IEC 29500 Strict) workbook with the ElementTree parser."""
    z = zipfile.ZipFile(path)
    ss = []
    root = ET.fromstring(z.read("xl/sharedStrings.xml"))
    for si in root.findall("m:si", NS):
        ss.append("".join(t.text or "" for t in si.iter("{http://purl.oclc.org/ooxml/spreadsheetml/main}t")))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    rmap = {r.get("Id"): r.get("Target") for r in rels}

    def col_to_idx(col):
        n = 0
        for ch in col:
            n = n * 26 + (ord(ch) - 64)
        return n

    out = {}
    for sh in wb.find("m:sheets", NS):
        name = sh.get("name")
        rid = sh.get("{http://purl.oclc.org/ooxml/officeDocument/relationships}id")
        tgt = rmap[rid].lstrip("/")
        if not tgt.startswith("xl/"):
            tgt = "xl/" + tgt
        sroot = ET.fromstring(z.read(tgt))
        rows = []
        for row in sroot.findall(".//m:sheetData/m:row", NS):
            cells = {}
            for c in row.findall("m:c", NS):
                ref = c.get("r")
                col = re.match(r"[A-Z]+", ref).group(0)
                t = c.get("t")
                v = c.find("m:v", NS)
                if v is None or v.text is None:
                    val = None
                elif t == "s":
                    val = ss[int(v.text)]
                else:
                    val = v.text
                cells[col] = val
            if cells:
                width = max(col_to_idx(c) for c in cells)
                arr = [None] * width
                for c, v in cells.items():
                    arr[col_to_idx(c) - 1] = v
                rows.append(arr)
        out[name] = rows
    return out


def open_book(fn):
    path = os.path.join(CACHE, fn)
    if fn.endswith(".xls"):
        book = xlrd.open_workbook(path)
        out = {}
        for i in range(book.nsheets):
            ws = book.sheet_by_index(i)
            out[ws.name] = [[ws.cell_value(r, c) for c in range(ws.ncols)] for r in range(ws.nrows)]
        return out
    if fn == "jp_23-16.xlsx":
        return read_strict(path)
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    out = {}
    for sn in wb.sheetnames:
        ws = wb[sn]
        out[sn] = [list(r) for r in ws.iter_rows(values_only=True)]
    wb.close()
    return out


def to_int(v):
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return int(round(v))
    s = str(v).strip().replace(",", "").replace(" ", "").replace("\u3000", "")
    s = s.replace("▲", "-").replace("−", "-").replace("－", "-")
    try:
        return int(float(s))
    except Exception:
        return None


def sheet_of(book, must_have, must_not=("事故",)):
    for sn, rows in book.items():
        if all(k in sn for k in must_have) and not any(k in sn for k in must_not):
            return sn, rows
    return None, None


def find_total_row(rows):
    for row in rows:
        for v in row:
            if v is not None and "全産業" in str(v):
                return row
    return None


def extract_pair(row, lo, hi):
    nums = [to_int(v) for v in row]
    nums = [n for n in nums if n is not None and lo <= n <= hi]
    if not nums:
        return None, None
    if len(nums) == 1:
        return nums[0], None
    return nums[0], nums[1]


def row_label(row):
    for v in row[:5]:
        if v is not None:
            s = str(v).strip().replace("\u3000", "")
            if s and not s.startswith("（注）") and s != "業種":
                return s
    return ""


def find_row_startswith(rows, prefix):
    for row in rows:
        lab = row_label(row)
        if lab and lab.startswith(prefix):
            return row
    return None


def first_int_in_row(row, lo=0, hi=10 ** 9):
    for v in row:
        n = to_int(v)
        if n is not None and lo <= n <= hi:
            # skip the label cell that might parse as a number (none do)
            return n
    return None


YEAR_FILE = {
    2014: "jp_14_kakutei.xls", 2015: "jp_15_kakutei.xls", 2016: "jp_16_kakutei.xls",
    2017: "jp_17-kakutei.xls", 2018: "jp_18-kakutei.xls", 2019: "jp_19-16.xlsx",
    2020: "jp_20-kakutei.xlsx", 2021: "jp_21-16.xlsx", 2022: "jp_22-16.xlsx",
    2023: "jp_23-16.xlsx", 2024: "jp_24-16.xlsx", 2025: "jp_25-16.xlsx",
}
IND_PREFIX = {
    "製造業": "製造業", "鉱業": "鉱業", "建設業": "建設業", "交通運輸事業": "交通運輸事業",
    "陸上貨物運送事業": "陸上貨物運送事業", "港湾運送業": "港湾運送業", "林業": "林業",
    "農業・畜産・水産業": "農業", "商業": "商業", "金融・広告": "金融", "通信": "通信",
    "保健衛生業": "保健衛生", "接客・娯楽": "接客", "清掃・と畜": "清掃", "警備業": "警備業",
    "その他": "その他",
}


def parse_year(year):
    fn = YEAR_FILE[year]
    book = open_book(fn)
    dsn, drows = sheet_of(book, ["死亡災害", "業種別"])
    isn, irows = sheet_of(book, ["死傷災害", "業種別"])
    d_cur, d_prev = extract_pair(find_total_row(drows), 500, 2000)
    i_cur, i_prev = extract_pair(find_total_row(irows), 100000, 300000)
    rec = {"year": year, "file": fn, "death_sheet": dsn, "injury_sheet": isn,
           "deaths": d_cur, "deaths_prev": d_prev, "injuries": i_cur, "injuries_prev": i_prev,
           "deaths_by_industry": {}, "injuries_by_industry": {}}
    for key, pref in IND_PREFIX.items():
        r = find_row_startswith(drows, pref)
        if r is not None:
            rec["deaths_by_industry"][key] = first_int_in_row(r)
        r = find_row_startswith(irows, pref)
        if r is not None:
            rec["injuries_by_industry"][key] = first_int_in_row(r)
    return rec


def parse_all_years():
    return {y: parse_year(y) for y in sorted(YEAR_FILE)}


def _num(s):
    s = str(s or "").replace(" ", "").replace(",", "").replace("\u3000", "")
    s = s.replace("▲", "-").replace("−", "-").replace("－", "-")
    try:
        return int(float(s))
    except Exception:
        return None


BESSHI_LABEL = {
    "全産業": "全産業", "製造業": "製造業", "鉱業": "鉱業", "建設業": "建設業",
    "交通運輸事業": "交通運輸事業", "陸上貨物運送事業": "陸上貨物運送事業", "港湾運送業": "港湾運送業",
    "林業": "林業", "農業畜産水産業": "農業・畜産・水産業", "商業": "商業", "金融広告": "金融・広告",
    "通信": "通信", "保健衛生業": "保健衛生業", "接客娯楽": "接客・娯楽", "清掃と畜": "清掃・と畜",
    "警備業": "警備業", "その他": "その他",
}
YEARS_BESSHI = [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024]


def parse_besshi_tables():
    """Parse 別表1 (deaths) and 別表2 (injuries) from the 2024 definitive PDF (2015-2024)."""
    import pymupdf
    doc = pymupdf.open(os.path.join(CACHE, "jp_r6_teisei_besshi.pdf"))
    out = {}
    for pno, name in [(2, "deaths"), (3, "injuries")]:
        tab = doc[pno].find_tables().tables[0].extract()
        for r in tab:
            label = re.sub(r"[\s・　]", "", r[0] or "")
            if not label or label.startswith("うち"):
                continue
            if label not in BESSHI_LABEL:
                continue
            key = BESSHI_LABEL[label]
            vals = [_num(x) for x in r[1:11]]
            out.setdefault(key, {})[name] = dict(zip(YEARS_BESSHI, vals))
    doc.close()
    return out
