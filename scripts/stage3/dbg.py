import re
from pathlib import Path
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-日本劳动灾害统计测量审计")
ms=(S3/"Manuscript_draft_v0.1.md").read_text(encoding="utf-8")
i=ms.index("**Panel B. Separate COVID-19 tables and hypothetical old-definition totals, 2022-2025**")
print(ms[i:i+700])
supp=(S3/"Supplementary_Tables_S1_S6_Japan.md").read_text(encoding="utf-8")
print("count25", supp.count("| 25 |"), "in", "25 files" in supp)
print([l for l in supp.splitlines() if l.startswith("| 2") and "ILOSTAT" in l][:3])
print("s4a", "| 2022 | 132355 | 155989 |" in supp, "s4b", "| 2024 | 7042 |" in supp, "s5", "118478" in supp and "115339" in supp)
