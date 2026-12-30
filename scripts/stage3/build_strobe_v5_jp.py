# -*- coding: utf-8 -*-
"""Build STROBE_checklist_en_v5_Japan.md from v4 (manuscript v0.5 header hash)."""
import hashlib
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-日本劳动灾害统计测量审计")
ms_path = S3 / "Manuscript_draft_v0.5.md"
ms = ms_path.read_text(encoding="utf-8")
text = (S3 / "STROBE_checklist_en_v4_Japan.md").read_text(encoding="utf-8")
lines = ms.splitlines()
old = ("> Manuscript: Manuscript_draft_v0.4.md (263 lines, SHA-256 43c50020698c815029603ab142bbac646bd4de2e3134c2fdff5ab41e9d5bef4d). "
       "Line numbers refer to that file. Date: 30 December 2026.")
new = (f"> Manuscript: Manuscript_draft_v0.5.md ({len(lines)} lines, SHA-256 {hashlib.sha256(ms_path.read_bytes()).hexdigest()}). "
       "Line numbers refer to that file. Date: 30 December 2026.")
assert text.count(old) == 1
text = text.replace(old, new)
for ln, phrase in [(1, "Counting rules"), (5, "**Background**"), (17, "Work accident statistics guide"),
                   (25, "We asked four questions"), (31, "We conducted a cross-source measurement audit"),
                   (39, "A fatal accident is a death at work"), (59, "Calculations used Python"),
                   (63, "### The 2014-2025 series"), (103, "In the published MHLW series"),
                   (126, "### Limitations"), (132, "The MHLW work accident statistics"),
                   (142, "**Data availability**"), (138, "**Funding** None.")]:
    got = lines[ln - 1] if ln - 1 < len(lines) else ""
    assert phrase in got, (ln, phrase, got[:80])
leg_start = next(i for i, l in enumerate(lines, 1) if l.strip() == "### Figure legends")
assert f"Figure legends (lines {leg_start}-{len(lines)})" in text
out = S3 / "STROBE_checklist_en_v5_Japan.md"
out.write_text(text, encoding="utf-8", newline="\n")
print("wrote", out, out.stat().st_size, hashlib.sha256(out.read_bytes()).hexdigest(), "fig lines", leg_start, len(lines))
print("reported", text.count("| Reported |"), "na", text.count("| Not applicable |"), "partial", text.count("| Partial |"))
