# -*- coding: utf-8 -*-
"""Build Manuscript_draft_v0.4 from v0.3: fix Gate B v2 sentence-level P1/P2 items
(rounding-sensitivity design and bounds, 0.99->0.93 pp exact 9.93, 2020 denominator
wording, ILOSTAT propagation wording, separate-table sentence, abstract precision and
word count, comma splice, rate-table qualifier, rule label, STROBE 1b word count)."""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-日本劳动灾害统计测量审计"
V03 = S3 / "Manuscript_draft_v0.3.md"
V04 = S3 / "Manuscript_draft_v0.4.md"
text = V03.read_text(encoding="utf-8")

EDITS = [
    # Abstract precision and word count (keep <= 250)
    ("Healthcare injuries grew 76.20%, accounting for 42.04% of the net increase.",
     "Healthcare injuries grew 76.20% (2015-2024), accounting for 42.04% of the net increase."),
    ("using 22 frozen files (annual workbooks, rate tables, correction notice, definitions)",
     "using 22 frozen files (workbooks, rate tables, correction notice, definitions)"),
    # comma splice
    ("(18 and 6,041 in 2020, 89 and 19,332 in 2021), This is consistent with sector-by-sector removal of COVID-19 cases, although offsetting changes within sectors cannot be excluded.",
     "(18 and 6,041 in 2020, 89 and 19,332 in 2021). This is consistent with sector-by-sector removal of COVID-19 cases, although offsetting changes within sectors cannot be excluded."),
    # separate-table final sentence
    ("The 2022 separate table exceeding the headline total shows the break is large, and a scope note alone does not restore comparability.",
     "The 2022 separate table exceeding the headline total shows that a large COVID-19 series sits outside the headline counts, and as currently documented the separate tables cannot be treated as part of the same case series."),
    # rounding sensitivity design and bounds
    ("The denominator adds 0.29 percentage points as the simple difference between 4.66% and 4.37%, and 0.28 percentage points in the logarithmic decomposition; perturbing each printed rate by plus or minus 0.00005 moves the simple difference to 0.28-0.30 percentage points and the logarithmic term to 0.27-0.28 percentage points. Under the same perturbation the 2020 dosuritsu change stays within 3.03-3.04%, the 2020 implied-hours change within -3.33% to -3.32%, and the 2021 implied-worker change within -0.005% to +0.004%.",
     "The denominator adds 0.29 percentage points as the simple difference between 4.66% and 4.37%, and 0.28 percentage points in the logarithmic decomposition. Perturbing each printed rate in turn by plus or minus 0.00005 (others at their printed value) moves the simple difference to 0.28-0.29 percentage points and the logarithmic term to 0.27-0.28 percentage points; varying all four rates of the two-year comparison jointly across that interval gives 0.28-0.30 and 0.26-0.29 percentage points. Under the joint perturbation the 2020 dosuritsu change spans 3.02-3.04%, the 2020 implied-hours change -3.34% to -3.32%, the 2021 implied-hours change -0.29% to -0.27% and the 2021 implied-worker change -0.005% to +0.004%."),
    ("would overstate the 2021 rate change by 9.94 percentage points.",
     "would overstate the 2021 senninritsu change by 9.93 percentage points."),
    ("(rho 0.745, p=0.0133; Figure 2C). No rate table for 2025 was published.",
     "(rho 0.745, p=0.0133; Figure 2C). No rate table for 2025 was published in the frozen files."),
    ("while all industries rose 16.69% and industries other than healthcare rose 10.65%.",
     "while all industries rose 16.69% and industries other than healthcare and sanitation rose 10.65%."),
    # Discussion 2020 denominator wording
    ("with implied hours changing the dosuritsu by 0.29 percentage points in 2021 (0.28 in the logarithmic decomposition) and by 3.03% in 2020.",
     "with implied hours changing the dosuritsu by 0.29 percentage points in 2021 (0.28 in the logarithmic decomposition), and in 2020 the dosuritsu rose 3.03% while injuries fell 0.39% and implied hours fell 3.33%."),
    # rules label
    ("For analysts and practitioners we propose eight reading rules, each derived directly from the audit findings above and not independently validated guidance.",
     "For analysts and practitioners we propose eight reading and reporting rules, each derived directly from the audit findings above and not independently validated guidance."),
    # prevention paragraph
    ("because the ILOSTAT non-fatal series matches headline injuries minus deaths in 2014-2015 and the 2020-2021 COVID-19 scope change propagates to those data.",
     "because the ILOSTAT non-fatal series matches headline injuries minus deaths in 2014-2015 and the 2020-2021 COVID-19 scope change would be expected to propagate to any international series that reproduces the published MHLW counts."),
    ("would overstate the 2021 injury rise (14.31% against 4.37% restated) and the rate change by 9.94 percentage points,",
     "would overstate the 2021 injury rise (14.31% against 4.37% restated) and the 2021 senninritsu change by 9.93 percentage points,"),
    ("and the growth of healthcare injuries (76.20% in 2015-2024, 42.04% of the net increase, 14.25% of all injuries in 2025) are the two structural priorities visible in the published aggregates.",
     "and the growth of healthcare and sanitation injuries (76.20% in 2015-2024, 42.04% of the net increase in injuries, 14.25% of all injuries in 2025) are the two visible structural priorities in the published aggregates."),
    # Limitations
    ("a plus or minus 0.00005 rounding perturbation moved the 2021 denominator contribution by at most 0.02 percentage points and the 2014-2024 endpoint changes by at most 0.01 percentage points,",
     "a plus or minus 0.00005 rounding perturbation (each rate in turn and jointly) moved the 2021 denominator contribution by at most 0.02 percentage points and the 2014-2024 endpoint changes by at most 0.01 percentage points,"),
    ("The ILOSTAT external comparison covers only 2011-2015 and no external same-source comparison after 2016 was available.",
     "The ILOSTAT external comparison covers only 2011-2015 and no external same-source comparison after 2015 was available."),
    # Tables
    ("Note: Restated values for 2020-2021 are the figures published in the 2022 and later workbooks. The 2022 separate COVID-19 table value is taken from the comparison column of the 2023 workbook.",
     "Note: Restated values for 2020-2021 are the figures published in the 2022 and later workbooks. The 2022 separate COVID-19 table value is taken from the prior-year comparison column of the 2023 workbook, which prints 2022 alongside 2023."),
    ("The correction notice lists nine corrected items: the press release body (two pages), supplementary table 8 and seven reference-material items (industry comparisons and series, older-worker rate charts, age-adjusted rate charts and foreign-worker figures).",
     "The correction notice lists nine corrected items: the press release body (two pages), supplementary table 8 and seven reference-material items (industry comparisons and series, older-worker rate charts, age-adjusted rate charts and foreign-worker figures). Panel A shows the four substantive numeric changes and the two unchanged headline totals."),
    ("A plus or minus 0.00005 perturbation of each printed rate changes the implied denominators by at most 0.005% and the year-on-year changes by at most 0.01 percentage points. No rate table for 2025 was published.",
     "A plus or minus 0.00005 perturbation of each printed rate changes the implied denominators by at most 0.005% and the year-on-year changes by at most 0.01 percentage points. No rate table for 2025 was published in the frozen files."),
]
for old, new in EDITS:
    n = text.count(old)
    assert n == 1, (n, old[:90])
    text = text.replace(old, new)

V04.write_text(text, encoding="utf-8", newline="\n")
lines = text.splitlines()
print("wrote", V04)
print("bytes", V04.stat().st_size, "lines", len(lines), "sha256", hashlib.sha256(V04.read_bytes()).hexdigest())
m = re.search(r"## Abstract\n(.*?)\n## Introduction", text, re.S)
abs_txt = m.group(1).split("**Keywords:**")[0]
abs_words = len(re.findall(r"\S+", abs_txt))
mi = text.index("## Introduction")
md = text.index("## Declarations")
body_wo = len(re.findall(r"\S+", "\n".join(l for l in text[mi:md].splitlines() if not l.startswith("#"))))
body_in = len(re.findall(r"\S+", text[mi:md]))
print("abstract_words", abs_words, "body_words", body_wo, "incl_headings", body_in)
print("9.94 count", text.count("9.94"), "9.93 count", text.count("9.93"))
for kw in ("old-definition", "contributed", "doi:", "after 2016", "propagates to those data"):
    print("residual", kw, text.count(kw))
