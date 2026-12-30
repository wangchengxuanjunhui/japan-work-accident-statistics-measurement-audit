# -*- coding: utf-8 -*-
"""Stage-1 freeze + parse of the Japan MHLW work-accident statistics (round-028 candidate 1).

Freezes the 12 yearly workbooks (2014-2025), the 4 anzeninfo tables, the correction/definition PDFs
and the HTML pages into _cache, computes SHA-256, parses total and industry series, compares
vintages, and runs internal-consistency assertions.
"""
import os, re, json, shutil, hashlib, datetime, warnings, zipfile
import xml.etree.ElementTree as ET
import openpyxl, xlrd, pymupdf

warnings.filterwarnings("ignore")

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "_cache")
RADAR = os.path.abspath(os.path.join(BASE, "..", "..", "round028_radar", "_cache_r28"))
OUT_DIR = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段1-B-日本劳动灾害统计测量审计"))
os.makedirs(CACHE, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

# ---------------------------------------------------------------- freeze sources
RADAR_FILES = {
    "jp_20-kakutei.xlsx": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/20-kakutei.xlsx",
    "jp_21-16.xlsx": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/21-16.xlsx",
    "jp_22-16.xlsx": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/22-16.xlsx",
    "jp_23-16.xlsx": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/23-16.xlsx",
    "jp_24-16.xlsx": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/24-16.xlsx",
    "jp_25-16.xlsx": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/25-16.xlsx",
    "jp_r6_16_sibou.xlsx": "https://anzeninfo.mhlw.go.jp/user/anzen/tok/r6_16_sibou.xlsx",
    "jp_r6_16_sisyou.xlsx": "https://anzeninfo.mhlw.go.jp/user/anzen/tok/r6_16_sisyou.xlsx",
    "jp_r6_senninritsu.xlsx": "https://anzeninfo.mhlw.go.jp/user/anzen/tok/r6_senninritsu.xlsx",
    "jp_h26-r6_dosuritsu.xlsx": "https://anzeninfo.mhlw.go.jp/user/anzen/tok/h26-r6_dosuritsu.xlsx",
    "jp_teisei_2024.pdf": "https://www.mhlw.go.jp/content/11302000/001545622.pdf",
    "jp_r6_teisei_besshi.pdf": "https://www.mhlw.go.jp/content/11302000/001543319.pdf",
    "jp_r6_sankou.pdf": "https://www.mhlw.go.jp/content/11302000/001543320.pdf",
    "jp_rousai_shuukei.pdf": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/dl/rousai_shuukei.pdf",
    "jp_rousai_hassei_index.html": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/",
    "jp_anzeninfo_r06.html": "https://anzeninfo.mhlw.go.jp/user/anzen/tok/anst00_r06.html",
}
HIST_FILES = {
    "jp_14_kakutei.xls": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/14_kakutei.xls",
    "jp_15_kakutei.xls": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/15_kakutei.xls",
    "jp_16_kakutei.xls": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/16_kakutei.xls",
    "jp_17-kakutei.xls": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/17-kakutei.xls",
    "jp_18-kakutei.xls": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/18-kakutei.xls",
    "jp_19-16.xlsx": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/19-16.xlsx",
}
ALL_SOURCES = dict(RADAR_FILES)
ALL_SOURCES.update(HIST_FILES)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


manifest = {"created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "files": {}}
for name, url in ALL_SOURCES.items():
    src = os.path.join(RADAR, name)
    if not os.path.exists(src):
        src = os.path.join(CACHE, name)
    dst = os.path.join(CACHE, name)
    if os.path.abspath(src) != os.path.abspath(dst):
        shutil.copy2(src, dst)
    manifest["files"][name] = {"url": url, "bytes": os.path.getsize(dst), "sha256": sha256(dst)}
with open(os.path.join(OUT_DIR, "stage1_jp_source_manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)
print("frozen sources:", len(manifest["files"]))

# ---------------------------------------------------------------- readers
NS = {"m": "http://purl.oclc.org/ooxml/spreadsheetml/main"}


def read_strict(fn):
    z = zipfile.ZipFile(fn)
    ss = []
    root = ET.fromstring(z.read("xl/sharedStrings.xml"))
    for si in root.findall("m:si", NS):
        ss.append("".join(t.text or "" for t in si.iter("{http://purl.oclc.org/ooxml/spreadsheetml/main}t")))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    rmap = {r.get("Id"): r.get("Target") for r in rels}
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
            r = {}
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
                r[col] = val
            if r:
                rows.append(r)
        def col_to_idx(col):
            n = 0
            for ch in col:
                n = n * 26 + (ord(ch) - 64)
            return n
        out[name] = []
        for r in rows:
            width = max(col_to_idx(c) for c in r)
            arr = [None] * width
            for c, v in r.items():
                arr[col_to_idx(c) - 1] = v
            out[name].append(arr)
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
    if v is None:
        return None
    if isinstance(v, bool):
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
    if len(nums) < 2:
        return (nums[0] if nums else None), None
    return nums[0], nums[1]


def find_industry_row(rows, prefix):
    for row in rows:
        for v in row[:2]:
            if v is not None and str(v).strip().replace("\u3000", "").startswith(prefix):
                return row
    return None


YEAR_FILE = {
    2014: "jp_14_kakutei.xls",
    2015: "jp_15_kakutei.xls",
    2016: "jp_16_kakutei.xls",
    2017: "jp_17-kakutei.xls",
    2018: "jp_18-kakutei.xls",
    2019: "jp_19-16.xlsx",
    2020: "jp_20-kakutei.xlsx",
    2021: "jp_21-16.xlsx",
    2022: "jp_22-16.xlsx",
    2023: "jp_23-16.xlsx",
    2024: "jp_24-16.xlsx",
    2025: "jp_25-16.xlsx",
}
IND_PREFIX = {
    "製造業": "製造業", "鉱業": "鉱業", "建設業": "建設業", "交通運輸事業": "交通運輸事業",
    "陸上貨物運送事業": "陸上貨物運送事業", "港湾運送業": "港湾運送業", "林業": "林業",
    "農業・畜産・水産業": "農業", "商業": "商業", "金融・広告": "金融", "通信": "通信",
    "保健衛生業": "保健衛生", "接客・娯楽": "接客", "清掃・と畜": "清掃", "警備業": "警備業", "その他": "その他",
}

yearly = {}
for year, fn in YEAR_FILE.items():
    book = open_book(fn)
    dsn, drows = sheet_of(book, ["死亡災害", "業種別"])
    isn, irows = sheet_of(book, ["死傷災害", "業種別"])
    drow = find_total_row(drows)
    irow = find_total_row(irows)
    d_cur, d_prev = extract_pair(drow, 500, 2000)
    i_cur, i_prev = extract_pair(irow, 100000, 300000)
    rec = {"file": fn, "death_sheet": dsn, "injury_sheet": isn,
           "deaths": d_cur, "deaths_prev": d_prev, "injuries": i_cur, "injuries_prev": i_prev,
           "deaths_by_industry": {}, "injuries_by_industry": {}}
    for key, pref in IND_PREFIX.items():
        r = find_industry_row(drows, pref)
        if r is not None:
            vals = [to_int(v) for v in r]
            nums = [n for n in vals if n is not None]
            rec["deaths_by_industry"][key] = nums[0] if nums else None
        r = find_industry_row(irows, pref)
        if r is not None:
            vals = [to_int(v) for v in r]
            nums = [n for n in vals if n is not None]
            rec["injuries_by_industry"][key] = nums[0] if nums else None
    yearly[year] = rec

for y in sorted(yearly):
    r = yearly[y]
    print(y, r["deaths"], r["deaths_prev"], r["injuries"], r["injuries_prev"],
          "ind_d", len(r["deaths_by_industry"]), "ind_i", len(r["injuries_by_industry"]))
    print("   d_ind", r["deaths_by_industry"])
    print("   i_ind", r["injuries_by_industry"])
