# -*- coding: utf-8 -*-
"""Build Supplementary_Tables_S1_S6_Japan_v05.md from the v0.4 file with the
raw pipes inside the S5 ILOSTAT note cell escaped so the table renders with
9 columns. No number or word is changed."""
import hashlib
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-日本劳动灾害统计测量审计")
src = (S3 / "Supplementary_Tables_S1_S6_Japan.md").read_text(encoding="utf-8")
pairs = [
    (" | Type of cases of occupational injuries:", r" \| Type of cases of occupational injuries:"),
    (" | Time period for occurrence of death:", r" \| Time period for occurrence of death:"),
]
n = 0
for old, new in pairs:
    n += src.count(old)
    src = src.replace(old, new)
assert n == 10, n
out = S3 / "Supplementary_Tables_S1_S6_Japan_v05.md"
out.write_text(src, encoding="utf-8", newline="\n")
print("wrote", out, out.stat().st_size, hashlib.sha256(out.read_bytes()).hexdigest())
# table column width sanity
for line in src.splitlines():
    if line.startswith("| 201") and "Coverage of occupational" in line:
        cells = re.split(r"(?<!\\)\|", line.strip().strip("|"))
        assert len(cells) == 9, len(cells)
print("S5 rows escaped ok")
