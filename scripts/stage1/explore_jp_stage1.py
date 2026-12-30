# -*- coding: utf-8 -*-
"""Explore the frozen Japan MHLW work-accident workbooks (including the strict-OOXML 23-16 file)."""
import os, re, zipfile, warnings
import xml.etree.ElementTree as ET
import openpyxl
import pymupdf

warnings.filterwarnings("ignore")
BASE = os.path.dirname(os.path.abspath(__file__))
RADAR = os.path.abspath(os.path.join(BASE, "..", "..", "round028_radar", "_cache_r28"))

NS = {"m": "http://purl.oclc.org/ooxml/spreadsheetml/main"}


def read_strict(fn):
    z = zipfile.ZipFile(os.path.join(RADAR, fn))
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
            rows.append(r)
        out[name] = rows
    return out


def open_book(fn):
    if fn == "jp_23-16.xlsx":
        return read_strict(fn)
    wb = openpyxl.load_workbook(os.path.join(RADAR, fn), data_only=True, read_only=True)
    out = {}
    for sn in wb.sheetnames:
        ws = wb[sn]
        rows = []
        for r in ws.iter_rows(values_only=True):
            rows.append({chr(65 + i): v for i, v in enumerate(r)})
        out[sn] = rows
    wb.close()
    return out


def dump(fn, pat, n=16):
    book = open_book(fn)
    print("#####", fn, "sheets:", len(book))
    for sn in book:
        if pat in sn:
            print("---", repr(sn))
            for i, row in enumerate(book[sn][:n]):
                cols = sorted(row.keys(), key=lambda x: (len(x), x))
                print(i, [str(row.get(c))[:22] if row.get(c) is not None else "" for c in cols[:10]])


if __name__ == "__main__":
    for fn in ["jp_20-kakutei.xlsx", "jp_21-16.xlsx", "jp_22-16.xlsx", "jp_23-16.xlsx", "jp_24-16.xlsx", "jp_25-16.xlsx"]:
        dump(fn, "死亡災害(業種別", 12)
        dump(fn, "死傷災害（業種別", 12)
        dump(fn, "死傷災害(業種別", 12)
        dump(fn, "新型コロナ", 14)
        dump(fn, "別表", 20)
    print("===== anzeninfo sibou sheets")
    book = open_book("jp_r6_16_sibou.xlsx")
    for sn in book:
        print("---", repr(sn))
        for i, row in enumerate(book[sn][:10]):
            cols = sorted(row.keys(), key=lambda x: (len(x), x))
            print(i, [str(row.get(c))[:20] if row.get(c) is not None else "" for c in cols[:10]])
    print("===== anzeninfo sisyou sheets")
    book = open_book("jp_r6_16_sisyou.xlsx")
    for sn in book:
        print("---", repr(sn))
        for i, row in enumerate(book[sn][:6]):
            cols = sorted(row.keys(), key=lambda x: (len(x), x))
            print(i, [str(row.get(c))[:20] if row.get(c) is not None else "" for c in cols[:10]])
    print("===== senninritsu")
    book = open_book("jp_r6_senninritsu.xlsx")
    for sn in book:
        print("---", repr(sn))
        for i, row in enumerate(book[sn][:20]):
            cols = sorted(row.keys(), key=lambda x: (len(x), x))
            print(i, [str(row.get(c))[:20] if row.get(c) is not None else "" for c in cols[:8]])
    print("===== dosuritsu")
    book = open_book("jp_h26-r6_dosuritsu.xlsx")
    sn = list(book)[0]
    print("---", repr(sn))
    for i, row in enumerate(book[sn][:20]):
        cols = sorted(row.keys(), key=lambda x: (len(x), x))
        print(i, [str(row.get(c))[:20] if row.get(c) is not None else "" for c in cols[:8]])
    print("===== PDF text samples")
    for fn in ["jp_teisei_2024.pdf", "jp_r6_sankou.pdf", "jp_rousai_shuukei.pdf"]:
        doc = pymupdf.open(os.path.join(RADAR, fn))
        print("###", fn, doc.page_count)
        for i in range(min(3, doc.page_count)):
            t = doc[i].get_text().strip().replace("\n", " | ")
            print(i, t[:600])
        doc.close()
