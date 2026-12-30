# -*- coding: utf-8 -*-
"""Build STROBE_checklist_en_v3_Japan.md from v2 (update manuscript header, Figure legends
line anchors after 5 references removed, and align two item notes flagged by Gate B v1)."""
import hashlib
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-日本劳动灾害统计测量审计")
ms_path = S3 / "Manuscript_draft_v0.3.md"
ms = ms_path.read_text(encoding="utf-8")
v3 = S3 / "STROBE_checklist_en_v2_Japan.md"
text = v3.read_text(encoding="utf-8")
lines_ms = ms.splitlines()
fig_leg_start = next(i for i, l in enumerate(lines_ms, 1) if l.strip() == "### Figure legends")
fig_leg_end = len(lines_ms)
print("figure legends lines", fig_leg_start, fig_leg_end)

edits = [
    ("> Manuscript: Manuscript_draft_v0.2.md (268 lines, SHA-256 4d925a11f37492943b470b7e46fba5aee2b7715de801143b54b16b8aad92bff3). Line numbers refer to that file. Date: 30 December 2026.",
     f"> Manuscript: Manuscript_draft_v0.3.md ({len(lines_ms)} lines, SHA-256 {hashlib.sha256(ms_path.read_bytes()).hexdigest()}). Line numbers refer to that file. Date: 30 December 2026."),
    ("| 13c | Flow diagram | Reported | 33-39, 59 | Not applicable to aggregate tables; the source-to-panel path is described in text |",
     "| 13c | Flow diagram | Reported | 33-39, 59 | No participant flow for aggregate tables; the source-to-panel path is described in text |"),
    ("| 15 | Numbers of outcome events or summary measures | Reported | 63-97, Tables 1-4, Figure legends (lines 258-268) | All annual counts and rates with denominators and gaps |",
     f"| 15 | Numbers of outcome events or summary measures | Reported | 63-97, Tables 1-4, Figure legends (lines {fig_leg_start}-{fig_leg_end}) | All annual counts and rates with denominators and gaps |"),
    ("| 16c | Translate relative risk into absolute risk | Reported | 63-97 | Absolute counts and rates per 1,000 or per million hours reported directly; no relative risk translation |",
     "| 16c | Translate relative risk into absolute risk | Reported | 63-97 | Absolute counts and rates per 1,000 or per million hours are reported directly, so no relative-to-absolute risk translation arises |"),
]
for old, new in edits:
    assert text.count(old) == 1, old[:60]
    text = text.replace(old, new)
# verify the line anchors still point to the expected content areas
anchors = {
    "abstract 5-13": "**Background**",
    "intro 17": "Work accident statistics guide",
    "methods 29-31": "Study design and reporting",
    "data 33-35": "Data sources and frozen files",
    "definitions 37-39": "### Definitions",
    "procedures 41-59": "### Audit procedures",
    "results 63-97": "### The 2014-2025 series",
    "discussion 101-109": "### Main findings",
    "implications 111-124": "### Implications for surveillance practice",
    "limitations 126-128": "### Limitations",
    "conclusions 130-132": "## Conclusions",
    "funding 138": "**Funding** None.",
}
for label, phrase in anchors.items():
    assert phrase in ms, label
out = S3 / "STROBE_checklist_en_v3_Japan.md"
out.write_text(text, encoding="utf-8", newline="\n")
print("wrote", out, out.stat().st_size, hashlib.sha256(out.read_bytes()).hexdigest())
print("reported", text.count("| Reported |"), "na", text.count("| Not applicable |"), "partial", text.count("| Partial |"))
