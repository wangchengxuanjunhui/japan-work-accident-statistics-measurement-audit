import csv, json
from pathlib import Path
S2 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段2-B-日本劳动灾害统计测量审计")
rows=list(csv.DictReader(open(S2/"jp_industry_panel_2015_2025.csv",encoding="utf-8-sig")))
tert={"商業","金融・広告","通信","保健衛生業","接客・娯楽","清掃・と畜","警備業","その他"}
for y in ["2015","2024","2025"]:
    r=[x for x in rows if x["year"]==y]
    print(y, len(r), sum(int(x["deaths_restated"]) for x in r), sum(int(x["injuries_restated"]) for x in r),
          "tert", sum(int(x["deaths_restated"]) for x in r if x["industry"] in tert), sum(int(x["injuries_restated"]) for x in r if x["industry"] in tert))
res=json.load(open(S2/"stage2_jp_results.json",encoding="utf-8"))
print(res["robustness"]["R6_2014_boundary"])
