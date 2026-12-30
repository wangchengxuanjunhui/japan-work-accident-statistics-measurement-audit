# -*- coding: utf-8 -*-
"""Split each correction page into 正 / 誤 blocks and list numeric differences."""
import os, re
import pymupdf

BASE = os.path.dirname(os.path.abspath(__file__))
RADAR = os.path.abspath(os.path.join(BASE, "..", "..", "round028_radar", "_cache_r28"))
doc = pymupdf.open(os.path.join(RADAR, "jp_teisei_2024.pdf"))


def nums(s):
    return re.findall(r"\d[\d,\.]*", s)


for i in range(1, doc.page_count):
    t = doc[i].get_text()
    if "（誤）" not in t:
        print("page", i, "no split marker, len", len(t))
        continue
    a, b = t.split("（誤）", 1)
    na, nb = nums(a), nums(b)
    # the 誤 block is the tail of the layout; report multiset diff
    from collections import Counter
    ca, cb = Counter(na), Counter(nb)
    only_a = list((ca - cb).elements())
    only_b = list((cb - ca).elements())
    print("== page", i, "| len 正", len(a), "len 誤", len(b))
    print("   only_in_正:", only_a[:40])
    print("   only_in_誤:", only_b[:40])
doc.close()
