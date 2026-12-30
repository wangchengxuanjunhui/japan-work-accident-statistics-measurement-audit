import json
from pathlib import Path
S3=Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-日本劳动灾害统计测量审计")
j=json.loads((S3/"stage3_v01_numbers_reconciliation.json").read_text(encoding="utf-8"))
from collections import Counter
c=Counter(x["id"][0] for x in j["checks"])
print(c, j["total_checks"], j["failed"])
