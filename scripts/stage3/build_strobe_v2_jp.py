# -*- coding: utf-8 -*-
"""Build STROBE_checklist_en_v2_Japan.md for Manuscript_draft_v0.2.md.

Anchors for lines 1-256 are unchanged from v1 (the v0.2 edits before line 256
were in-place substitutions on the same lines); the Figure legends section is
appended on lines 258-268.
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
V1 = S3 / "STROBE_checklist_en_v1_Japan.md"
MS02 = S3 / "Manuscript_draft_v0.2.md"
OUT = S3 / "STROBE_checklist_en_v2_Japan.md"

ms = MS02.read_text(encoding="utf-8")
lines = ms.splitlines()
nlines = len(lines)
assert nlines == 268, nlines
sha = hashlib.sha256(MS02.read_bytes()).hexdigest()

t = V1.read_text(encoding="utf-8")
old_hdr = "Manuscript_draft_v0.1.md (256 lines, SHA-256 eadca9cdffaacd51a394e7103888d414fa8d1b0081f7054ff5e045ca97b3d1d9)"
assert old_hdr in t
t = t.replace(old_hdr, f"Manuscript_draft_v0.2.md ({nlines} lines, SHA-256 {sha})")

repl = [
    ("| 14a | Descriptive characteristics | Reported | 63-97, Tables 1-4 |",
     "| 14a | Descriptive characteristics | Reported | 63-97, Tables 1-4, Figures 1-2 |"),
    ("| 14b | Number of outcome events or summary measures | Reported | 63-97, Tables 1-4 |",
     "| 14b | Number of outcome events or summary measures | Reported | 63-97, Tables 1-4, Figures 1-2 |"),
    ("| 15 | Numbers of outcome events or summary measures | Reported | 63-97, Tables 1-4 |",
     "| 15 | Numbers of outcome events or summary measures | Reported | 63-97, Tables 1-4, Figure legends (lines 258-268) |"),
]
for old, new in repl:
    assert t.count(old) == 1, (old[:60], t.count(old))
    t = t.replace(old, new)

checks = {
    1: "# Counting rules",
    5: "**Background**",
    9: "**Results**",
    13: "**Keywords:**",
    15: "## Introduction",
    27: "## Materials and Methods",
    29: "### Study design and reporting",
    37: "### Definitions",
    41: "### Audit procedures",
    59: "Calculations used Python 3.14.",
    61: "## Results",
    63: "### The 2014-2025 series",
    67: "### The COVID-19 definitional break",
    75: "### Overlap of the two headline series",
    79: "### The 22 August 2025 correction",
    85: "### Rate denominators",
    91: "### Industry structure",
    99: "## Discussion",
    101: "### Main findings",
    105: "### Comparison with previous studies",
    126: "### Limitations",
    130: "## Conclusions",
    134: "## Declarations",
    150: "## References",
    174: "## Tables",
    176: "### Table 1.",
    195: "### Table 2.",
    215: "### Table 3.",
    240: "### Table 4.",
    258: "### Figure legends",
    261: "(A) Annual deaths",
    263: "![Figure 1]",
    266: "(A) Published senninritsu",
    268: "![Figure 2]",
}
for ln, prefix in checks.items():
    assert lines[ln - 1].startswith(prefix), (ln, lines[ln - 1][:60], prefix)

items = [l for l in t.splitlines() if re.match(r"^\| \d+[a-z]? ", l)]
reported = [l for l in items if "| Reported |" in l]
na = [l for l in items if "| Not applicable |" in l]
partial = [l for l in items if "| Partial |" in l]
assert len(items) == 34 and len(reported) == 33 and len(na) == 1 and len(partial) == 0

OUT.write_text(t, encoding="utf-8", newline="\n")
print("wrote", OUT, "bytes", OUT.stat().st_size, "sha256", hashlib.sha256(OUT.read_bytes()).hexdigest())
print("lines", len(t.splitlines()), "items", len(items), "reported", len(reported), "na", len(na))
assert "Manuscript_draft_v0.1.md" not in t and "256 lines" not in t
