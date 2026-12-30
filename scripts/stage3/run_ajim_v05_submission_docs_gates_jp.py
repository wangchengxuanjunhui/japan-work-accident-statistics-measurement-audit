# -*- coding: utf-8 -*-
"""Run writing_check, gate_text and writing-gate on the AJIM v0.5 submission
documents (manuscript, title page, STROBE, supplementary, traceability,
cover letter, readiness record, round record)."""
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
    ("manuscript_v05", S3 / "Manuscript_draft_v0.5.md"),
    ("title_page_v05", S3 / "Title_Page_AJIM_v0.5.md"),
    ("strobe_v5", S3 / "STROBE_checklist_en_v5_Japan.md"),
    ("supplementary_v05", S3 / "Supplementary_Tables_S1_S6_Japan_v05.md"),
    ("numbers_traceability_v05", S3 / "Numbers_traceability_stage3_v05_Japan.md"),
    ("cover_letter_v05", S3 / "Cover_Letter_AJIM_v0.5.md"),
    ("readiness_record", S3 / "投稿就绪检查记录_AJIM_v0.5.md"),
    ("v05_round_record", S3 / "阶段3_v0.5_AJIM门A校样与门C与公开仓库与投稿包记录_20261230.md"),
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
    try:
        gt_json = json.loads(gt["stdout"])
    except Exception:
        gt_json = None
    try:
        wg_json = json.loads(wg["stdout"])
    except Exception:
        wg_json = None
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
        gt_summary = {"ok": gt_json.get("ok"), "fail": gt_json.get("fail"), "warn": gt_json.get("warn"),
                      "findings": gt_json.get("findings")}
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
    print(tag, "wc", wc["returncode"], "gt", gt["returncode"], "wg", wg["returncode"],
          wg_summary.get("level"), "ai", (wg_summary.get("ai") or {}).get("ai_score"),
          "gt_fail", (gt_summary or {}).get("fail"), "gt_warn", (gt_summary or {}).get("warn"))
    if wc["returncode"] != 0:
        print("  WC:", entry["writing_check_out"][:300])
    if isinstance(gt_summary, dict) and gt_summary.get("fail"):
        print("  GT:", gt_summary.get("findings"))
    if wg_summary.get("level") not in ("PASS", "PASS_WITH_WARN"):
        print("  WG:", wg_summary.get("blocking"), wg_summary.get("warnings"))

out["all_pass"] = all_pass
txt = json.dumps(out, ensure_ascii=False, indent=2) + "\n"
(HERE / "stage3_v05_doc_gates_jp.json").write_text(txt, encoding="utf-8")
(S3 / "stage3_v05_doc_gates_jp.json").write_text(txt, encoding="utf-8")
print("all_pass", all_pass)
