# -*- coding: utf-8 -*-
"""Inspect 2014-2019 MHLW annual workbooks (xls via xlrd, 19 xlsx via openpyxl)."""
import os, warnings
import xlrd
import openpyxl

warnings.filterwarnings("ignore")
BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "_cache")

for fn in ["jp_14_kakutei.xls", "jp_15_kakutei.xls", "jp_16_kakutei.xls", "jp_17-kakutei.xls", "jp_18-kakutei.xls"]:
    book = xlrd.open_workbook(os.path.join(CACHE, fn))
    print("#####", fn, "sheets:", book.nsheets)
    for i in range(book.nsheets):
        sn = book.sheet_by_index(i).name
        if ("死亡災害(業種別" in sn) or ("死傷災害（業種別" in sn) or ("死傷災害(業種別" in sn):
            ws = book.sheet_by_index(i)
            print("---", repr(sn), ws.nrows, ws.ncols)
            for r in range(min(10, ws.nrows)):
                print(r, [str(ws.cell_value(r, c))[:22] for c in range(min(11, ws.ncols))])

book = openpyxl.load_workbook(os.path.join(CACHE, "jp_19-16.xlsx"), data_only=True, read_only=True)
print("##### jp_19-16.xlsx", book.sheetnames)
for sn in book.sheetnames:
    if "死亡災害(業種別" in sn or "死傷災害（業種別" in sn or "死傷災害(業種別" in sn:
        ws = book[sn]
        print("---", repr(sn))
        for i, r in enumerate(ws.iter_rows(values_only=True)):
            if i > 9:
                break
            print(i, [str(v)[:22] if v is not None else "" for v in r[:10]])
book.close()
