# -*- coding: utf-8 -*-
"""Build Manuscript_draft_v0.2 from v0.1: add Figure 1 and Figure 2
citations in the text and a Figure legends section with the two captions
and embedded PNG links.

Reads v0.1 and figures/figure_captions.md; writes v0.2 only. Does not touch v0.1.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-日本劳动灾害统计测量审计"
V01 = S3 / "Manuscript_draft_v0.1.md"
V02 = S3 / "Manuscript_draft_v0.2.md"
CAP = S3 / "figures" / "figure_captions.md"

text = V01.read_text(encoding="utf-8")
cap_text = CAP.read_text(encoding="utf-8")

edits = [
    (
        "and injuries to 135,333 (-0.28% from 2024 and +13.22% from 2014) (Table 1).",
        "and injuries to 135,333 (-0.28% from 2024 and +13.22% from 2014) (Table 1, Figure 1A).",
    ),
    (
        "gaps of 89 deaths and 19,332 injuries (14.80%) (Table 2, Panel A).",
        "gaps of 89 deaths and 19,332 injuries (14.80%) (Table 2, Panel A; Figure 1A).",
    ),
    (
        "equal to 117.86%, 24.85%, 11.20% and 3.68% of headline injuries (Table 2, Panel B).",
        "equal to 117.86%, 24.85%, 11.20% and 3.68% of headline injuries (Table 2, Panel B; Figure 1B).",
    ),
    (
        "ILOSTAT fatal cases equal MHLW deaths in every year 2011-2015 (1,024, 1,093, 1,030, 1,057 and 972).",
        "ILOSTAT fatal cases equal MHLW deaths in every year 2011-2015 (1,024, 1,093, 1,030, 1,057 and 972; Figure 1D).",
    ),
    (
        "The headline 2024 totals of 746 deaths and 135,718 injuries were unchanged (Table 3, Panel A).",
        "The headline 2024 totals of 746 deaths and 135,718 injuries were unchanged (Table 3, Panel A, Figure 1C).",
    ),
    (
        "against 1.56, 1.69, 1.86, 1.92 and 1.91 million dispatched workers (Table 3, Panel B).",
        "against 1.56, 1.69, 1.86, 1.92 and 1.91 million dispatched workers (Table 3, Panel B, Figure 1C).",
    ),
    (
        "while restated injuries rose 13.54% (Table 4).",
        "while restated injuries rose 13.54% (Table 4; Figure 2A, 2B).",
    ),
    (
        "and with dosuritsu changes (rho 0.745, p=0.0133). No rate table for 2025 was published.",
        "and with dosuritsu changes (rho 0.745, p=0.0133; Figure 2C). No rate table for 2025 was published.",
    ),
    (
        "a 4.69 percentage-point increase between 2015 and 2024. Healthcare deaths were 11 (1.47%) in 2024",
        "a 4.69 percentage-point increase between 2015 and 2024 (Figure 2D). Healthcare deaths were 11 (1.47%) in 2024",
    ),
]
for old, new in edits:
    n = text.count(old)
    assert n == 1, (old[:70], n)
    text = text.replace(old, new)

cap_body = cap_text.split("# Figure captions", 1)[1].strip()
cap_paras = [p.strip() for p in cap_body.split("\n\n") if p.strip()]
assert len(cap_paras) == 2, len(cap_paras)
assert cap_paras[0].startswith("**Figure 1.") and cap_paras[1].startswith("**Figure 2.")
f1 = "Figure1_Japan_series_covid_correction.png"
f2 = "Figure2_Japan_rates_denominators_industry.png"
assert (S3 / "figures" / f1).exists() and (S3 / "figures" / f2).exists()
legends = (
    "\n\n### Figure legends\n\n"
    f"{cap_paras[0]}\n\n![Figure 1](figures/{f1})\n\n"
    f"{cap_paras[1]}\n\n![Figure 2](figures/{f2})\n"
)
text = text.rstrip("\n") + legends
V02.write_text(text, encoding="utf-8", newline="\n")

lines = text.splitlines()
print("wrote", V02)
print("bytes", V02.stat().st_size, "lines", len(lines), "sha256", hashlib.sha256(V02.read_bytes()).hexdigest())

mi = text.index("## Introduction")
mdecl = text.index("## Declarations")
body_wo = len(re.findall(r"\S+", "\n".join(l for l in text[mi:mdecl].splitlines() if not l.startswith("#"))))
body_in = len(re.findall(r"\S+", text[mi:mdecl]))
m = re.search(r"## Abstract\n(.*?)\n## Introduction", text, re.S)
abs_txt = m.group(1).split("**Keywords:**")[0]
abs_words = len(re.findall(r"\S+", abs_txt))
print("abstract_words", abs_words, "body_words", body_wo, "incl_headings_words", body_in)
print("tables", len(re.findall(r"^### Table \d+\.", text, re.M)))
print("figure_legends", "### Figure legends" in text, "fig1_caption", "**Figure 1." in text, "fig2_caption", "**Figure 2." in text)
for i, l in enumerate(lines, 1):
    if l.startswith("### Figure") or l.startswith("![Figure"):
        print(f"{i}: {l[:100]}")
