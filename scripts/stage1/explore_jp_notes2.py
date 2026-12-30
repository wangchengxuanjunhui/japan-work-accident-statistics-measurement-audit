# -*- coding: utf-8 -*-
"""Extract COVID sheet totals, rate definition notes, and the definition PDF text."""
import os, warnings
import openpyxl, pymupdf
from explore_jp_stage1 import open_book

warnings.filterwarnings("ignore")
BASE = os.path.dirname(os.path.abspath(__file__))
RADAR = os.path.abspath(os.path.join(BASE, "..", "..", "round028_radar", "_cache_r28"))

print("===== COVID sheet tails")
for fn in ["jp_22-16.xlsx", "jp_23-16.xlsx", "jp_24-16.xlsx"]:
    book = open_book(fn)
    for sn in book:
        if "新型コロナ" in sn:
            rows = book[sn]
            print("###", fn, repr(sn), len(rows))
            for i, r in enumerate(rows):
                vals = [str(r.get(c)).strip() if r.get(c) is not None else "" for c in ["A", "B", "C", "D", "E", "F"]]
                if any(vals):
                    print(i, vals)

print("===== senninritsu notes")
book = open_book("jp_r6_senninritsu.xlsx")
for sn in book:
    for r in book[sn][-8:]:
        vals = [str(v) for v in r.values() if v is not None and str(v).strip()]
        if vals:
            print(sn, "|", " | ".join(vals)[:600])

print("===== dosuritsu notes")
book = open_book("jp_h26-r6_dosuritsu.xlsx")
sn = list(book)[0]
for r in book[sn][-8:]:
    vals = [str(v) for v in r.values() if v is not None and str(v).strip()]
    if vals:
        print("|", " | ".join(vals)[:600])

print("===== shuukei PDF full")
doc = pymupdf.open(os.path.join(RADAR, "jp_rousai_shuukei.pdf"))
print(doc[0].get_text())
doc.close()

print("===== sankou PDF pages 1-21 short")
doc = pymupdf.open(os.path.join(RADAR, "jp_r6_sankou.pdf"))
for i in range(doc.page_count):
    t = doc[i].get_text()
    print("---- p", i, len(t), "|", t[:160].replace("\n", " "))
doc.close()
