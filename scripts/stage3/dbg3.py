import csv
from pathlib import Path
S2 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段2-B-日本劳动灾害统计测量审计")
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-日本劳动灾害统计测量审计")
def parse(text, marker):
    i=text.index(marker); seg=text[i:].splitlines(); rows=[]; started=False
    for line in seg[1:]:
        if line.startswith("|"):
            started=True
            cells=[c.strip() for c in line.strip().strip("|").split("|")]
            if all(set(c)<=set("-:") for c in cells): continue
            rows.append(cells)
        elif started: break
    return rows
ms=(S3/"Manuscript_draft_v0.1.md").read_text(encoding="utf-8")
t4=parse(ms,"### Table 4. Published rates and implied denominators, 2014-2024")
rr=list(csv.DictReader(open(S2/"jp_rates_panel_2014_2024.csv",encoding="utf-8-sig")))
for i,r in enumerate(rr):
    row=t4[i+1]
    print(r["year"], row[6:], "vs", [r[k] for k in ("senninritsu_yoy_pct","dosuritsu_yoy_pct","injuries_yoy_pct","implied_workers_yoy_pct","implied_hours_yoy_pct")])
