# -*- coding: utf-8 -*-
"""Run writing_check, gate_text and writing-gate on Japan stage 3 start documents."""
import datetime
import json
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-日本劳动灾害统计测量审计"
PY = sys.executable
WRITING_CHECK = r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts\writing_check.py"
GATE_TEXT = r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py"
WRITING_GATE = r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py"

docs = [
    ("innovation", S3 / "创新性评估.md"),
    ("target_journal", S3 / "目标刊推荐.md"),
    ("start_record", S3 / "阶段3_启动与创新性评估与定刊记录_20261230.md"),
]


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return {"cmd": cmd, "returncode": p.returncode, "stdout": p.stdout, "stderr": p.stderr}


out = {"generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "documents": {}}
all_pass = True
for tag, path in docs:
    if not path.exists():
        print(tag, "MISSING", path)
        all_pass = False
        continue
    wc = run([PY, WRITING_CHECK, str(path)])
    gt = run([PY, GATE_TEXT, str(path), "--json"])
    wg = run([PY, WRITING_GATE, str(path), "--json"])
    gt_json = None
    try:
        gt_json = json.loads(gt["stdout"])
    except Exception:
        pass
    wg_json = None
    try:
        wg_json = json.loads(wg["stdout"])
    except Exception:
        pass
    out["documents"][tag] = {"path": str(path), "bytes": path.stat().st_size, "writing_check": wc,
                             "gate_text": gt_json, "gate_text_rc": gt["returncode"],
                             "writing_gate": wg_json, "writing_gate_rc": wg["returncode"]}
    ok = wc["returncode"] == 0 and gt["returncode"] == 0 and wg["returncode"] == 0
    if not ok:
        all_pass = False
    wg_level = None
    if wg_json and isinstance(wg_json, list) and wg_json:
        wg_level = wg_json[0].get("level")
        ai = (wg_json[0].get("ai") or {}).get("ai_score")
    else:
        ai = None
    print(tag, "writing_check", wc["returncode"], "gate_text", gt["returncode"], "writing_gate", wg["returncode"], wg_level, "ai", ai)
    print("  writing_check:", (wc["stdout"] + wc["stderr"]).strip()[:300].replace("\n", " | "))
    print("  gate_text:", (gt["stdout"] + gt["stderr"]).strip()[:200].replace("\n", " "))

out["all_pass"] = all_pass
(HERE / "stage3_start_doc_gates_jp.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(S3 / "stage3_start_doc_gates_jp.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("all_pass", all_pass)
