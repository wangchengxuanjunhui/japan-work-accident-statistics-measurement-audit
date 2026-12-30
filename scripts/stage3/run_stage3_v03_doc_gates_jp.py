# -*- coding: utf-8 -*-
"""Run writing_check, gate_text and writing-gate on Japan stage 3 v0.3 documents."""
import datetime
import hashlib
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
    ("manuscript_v03", S3 / "Manuscript_draft_v0.3.md"),
    ("title_page_v03", S3 / "Title_Page_AJIM_v0.3.md"),
    ("strobe_v3", S3 / "STROBE_checklist_en_v3_Japan.md"),
    ("supplementary", S3 / "Supplementary_Tables_S1_S6_Japan.md"),
    ("numbers_traceability_v03", S3 / "Numbers_traceability_stage3_v03_Japan.md"),
    ("figure_captions", S3 / "figures" / "figure_captions.md"),
    ("rounding_sensitivity", S3 / "rounding_sensitivity_jp.md"),

    ("v03_record", S3 / "阶段3_v0.3_门B修订与复评与数字对账记录_20261230.md"),
]


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return {"returncode": p.returncode, "stdout": p.stdout, "stderr": p.stderr}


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
    wg_item = wg_json[0] if isinstance(wg_json, list) and wg_json else (wg_json or {})
    wg_summary = {
        "level": wg_item.get("level"),
        "ai": wg_item.get("ai"),
        "blocking": wg_item.get("blocking"),
        "warnings": wg_item.get("warnings"),
        "advisory_count": len(wg_item.get("advisory") or []),
    }
    gt_summary = None
    if isinstance(gt_json, dict):
        gt_summary = {"ok": gt_json.get("ok"), "fail": gt_json.get("fail"), "warn": gt_json.get("warn"), "findings": gt_json.get("findings")}
    entry = {
        "path": str(path),
        "bytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "writing_check_rc": wc["returncode"],
        "writing_check_out": (wc["stdout"] + wc["stderr"]).strip(),
        "gate_text_rc": gt["returncode"],
        "gate_text": gt_summary,
        "writing_gate_rc": wg["returncode"],
        "writing_gate": wg_summary,
    }
    out["documents"][tag] = entry
    ok = wc["returncode"] == 0 and gt["returncode"] == 0 and wg["returncode"] == 0
    if not ok:
        all_pass = False
    print(tag, "wc", wc["returncode"], "gt", gt["returncode"], "wg", wg["returncode"], wg_summary.get("level"), "ai", (wg_summary.get("ai") or {}).get("ai_score"), "gt_fail", (gt_summary or {}).get("fail"), "gt_warn", (gt_summary or {}).get("warn"))
    if wc["returncode"] != 0:
        print("  WC:", entry["writing_check_out"][:300])
    if gt["returncode"] != 0:
        print("  GT:", json.dumps(gt_summary, ensure_ascii=False)[:400])
    if wg["returncode"] != 0:
        print("  WG:", json.dumps(wg_item, ensure_ascii=False)[:400])

out["all_pass"] = all_pass
txt = json.dumps(out, ensure_ascii=False, indent=2) + "\n"
(HERE / "stage3_v03_doc_gates_jp.json").write_text(txt, encoding="utf-8")
(S3 / "stage3_v03_doc_gates_jp.json").write_text(txt, encoding="utf-8")
print("all_pass", all_pass)
