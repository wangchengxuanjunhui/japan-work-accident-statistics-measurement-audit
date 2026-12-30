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
t2b=parse(ms,"**Panel B. Separate COVID-19 tables and hypothetical old-definition totals, 2022-2025**")
cv=list(csv.DictReader(open(S2/"jp_covid_and_hypothetical_panel.csv",encoding="utf-8-sig")))
for i,c in enumerate(cv):
    want=[c["year"], f"{int(c['main_injuries_excluding_covid']):,}", f"{int(c['covid_separate_injuries']):,}", c["covid_pct_of_main"], f"{int(c['hypothetical_including_covid']):,}", c["hyp_pct_of_main"]]
    print(t2b[i+1], want, t2b[i+1]==want)
