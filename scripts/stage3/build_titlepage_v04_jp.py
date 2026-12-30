# -*- coding: utf-8 -*-
"""Build Title_Page_AJIM_v0.4.md from v0.3 (update metrics and STROBE v4 filename)."""
import hashlib
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-日本劳动灾害统计测量审计")
ms = (S3 / "Manuscript_draft_v0.4.md").read_text(encoding="utf-8")
m = re.search(r"## Abstract\n(.*?)\n## Introduction", ms, re.S)
abs_words = len(re.findall(r"\S+", m.group(1).split("**Keywords:**")[0]))
mi = ms.index("## Introduction")
md = ms.index("## Declarations")
body_wo = len(re.findall(r"\S+", "\n".join(l for l in ms[mi:md].splitlines() if not l.startswith("#"))))
body_in = len(re.findall(r"\S+", ms[mi:md]))
nrefs = len(re.findall(r"^\d+\. ", ms[ms.index("## References"):ms.index("## Tables")], re.M))
text = (S3 / "Title_Page_AJIM_v0.3.md").read_text(encoding="utf-8")
old = "**Manuscript metrics:** Structured abstract 249 words (limit 250), 5 keywords, 4 tables, 2 figures, 16 references (including 3 AJIM self-citations), and Supplementary Tables S1-S6 with an English STROBE checklist. Main text 4,144 words from Introduction to Conclusions (4,238 including section headings). AJIM has no word limit for Research Articles."
new = f"**Manuscript metrics:** Structured abstract {abs_words} words (limit 250), 5 keywords, 4 tables, 2 figures, {nrefs} references (including 3 AJIM self-citations), and Supplementary Tables S1-S6 with an English STROBE checklist. Main text {body_wo:,} words from Introduction to Conclusions ({body_in:,} including section headings). AJIM has no word limit for Research Articles."
assert text.count(old) == 1
text = text.replace(old, new)
old2 = "(STROBE_checklist_en_v3_Japan.md)"
assert text.count(old2) == 1
text = text.replace(old2, "(STROBE_checklist_en_v4_Japan.md)")
out = S3 / "Title_Page_AJIM_v0.4.md"
out.write_text(text, encoding="utf-8", newline="\n")
print("wrote", out, out.stat().st_size, hashlib.sha256(out.read_bytes()).hexdigest(), abs_words, body_wo, body_in, nrefs)
