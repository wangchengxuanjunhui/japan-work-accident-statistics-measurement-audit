import json
from pathlib import Path
j=json.loads(Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-日本劳动灾害统计测量审计\stage3_v01_doc_gates_jp.json").read_text(encoding="utf-8"))
for k,v in j["documents"].items():
    print("==",k, v["writing_gate"].get("level"), v["writing_gate"].get("ai"), "warnings", v["writing_gate"].get("warnings"))
