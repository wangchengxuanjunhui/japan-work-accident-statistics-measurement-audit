# -*- coding: utf-8 -*-
"""Build STROBE_checklist_en_v4_Japan.md from v3 (manuscript v0.4 header and 1b word count)."""
import hashlib
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-日本劳动灾害统计测量审计")
ms_path = S3 / "Manuscript_draft_v0.4.md"
ms = ms_path.read_text(encoding="utf-8")
text = (S3 / "STROBE_checklist_en_v3_Japan.md").read_text(encoding="utf-8")
lines = ms.splitlines()
edits = [
    ("> Manuscript: Manuscript_draft_v0.3.md (263 lines, SHA-256 59f6c7156496537ad833aad01bd7548ef1bc2dff2f19f006cb738924a54472b1). Line numbers refer to that file. Date: 30 December 2026.",
     f"> Manuscript: Manuscript_draft_v0.4.md ({len(lines)} lines, SHA-256 {hashlib.sha256(ms_path.read_bytes()).hexdigest()}). Line numbers refer to that file. Date: 30 December 2026."),
    ("Structured abstract of 248 words: Background, Methods, Results, Conclusions",
     "Structured abstract of 249 words: Background, Methods, Results, Conclusions"),
]
for old, new in edits:
    assert text.count(old) == 1, old[:60]
    text = text.replace(old, new)
# line-anchor sanity for v0.4
for ln, phrase in [(1, "Counting rules"), (5, "**Background**"), (17, "Work accident statistics guide"),
                   (25, "We asked four questions"), (31, "We conducted a cross-source measurement audit"),
                   (39, "A fatal accident is a death at work"), (59, "Calculations used Python"), (63, "### The 2014-2025 series"),
                   (103, "In the published MHLW series"), (126, "### Limitations"), (132, "The MHLW work accident statistics"),
                   (138, "**Funding** None.")]:
    got = lines[ln - 1] if ln - 1 < len(lines) else ""
    assert phrase in got, (ln, phrase, got[:80])
leg_start = next(i for i, l in enumerate(lines, 1) if l.strip() == "### Figure legends")
assert f"Figure legends (lines {leg_start}-{len(lines)})" in text
out = S3 / "STROBE_checklist_en_v4_Japan.md"
out.write_text(text, encoding="utf-8", newline="\n")
print("wrote", out, out.stat().st_size, hashlib.sha256(out.read_bytes()).hexdigest(), "fig lines", leg_start, len(lines))
print("reported", text.count("| Reported |"), "na", text.count("| Not applicable |"), "partial", text.count("| Partial |"))
