# -*- coding: utf-8 -*-
"""Dump notes / covid totals / correction text for the Japan stage-1 audit."""
import os, warnings
import openpyxl, pymupdf
from explore_jp_stage1 import open_book

warnings.filterwarnings("ignore")
BASE = os.path.dirname(os.path.abspath(__file__))
RADAR = os.path.abspath(os.path.join(BASE, "..", "..", "round028_radar", "_cache_r28"))

print("===== notes of key sheets")
for fn in ["jp_20-kakutei.xlsx", "jp_21-16.xlsx", "jp_22-16.xlsx", "jp_23-16.xlsx", "jp_24-16.xlsx", "jp_25-16.xlsx"]:
    book = open_book(fn)
    print("#####", fn)
    for sn in book:
        if "死亡災害(業種別" in sn or "死傷災害（業種別" in sn or "死傷災害(業種別" in sn:
            rows = book[sn]
            print("---", repr(sn), "rows", len(rows))
            for r in rows[-8:]:
                vals = [str(v).strip() for k, v in r.items() if v is not None and str(v).strip()]
                if vals:
                    print("  ", " | ".join(vals)[:400])

print("===== COVID totals")
for fn in ["jp_22-16.xlsx", "jp_23-16.xlsx", "jp_24-16.xlsx", "jp_25-16.xlsx"]:
    book = open_book(fn)
    for sn in book:
        if "新型コロナ" in sn:
            rows = book[sn]
            print("###", fn, repr(sn), len(rows))
            for i, r in enumerate(rows[:8]):
                vals = [str(r.get(c)).strip() if r.get(c) is not None else "" for c in ["A", "B", "C", "D", "E", "F"]]
                print(i, vals)
            # search row with 全産業
            for r in rows:
                vals = [str(v) for v in r.values() if v is not None]
                if any("全産業" in str(v) or "計" == str(v).strip() for v in vals):
                    print("TOTALROW", [str(r.get(c)) for c in ["A", "B", "C", "D", "E", "F"]])
                    break

print("===== teisei PDF full text")
for fn in ["jp_teisei_2024.pdf", "jp_r6_teisei_besshi.pdf"]:
    doc = pymupdf.open(os.path.join(RADAR, fn))
    print("####", fn, doc.page_count)
    for i in range(doc.page_count):
        t = doc[i].get_text()
        print("---- page", i)
        print(t[:1800])
    doc.close()
