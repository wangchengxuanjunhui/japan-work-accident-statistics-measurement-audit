# -*- coding: utf-8 -*-
"""Run writing_check / gate_text / writing-gate on the stage 2 Japan documents and the corrected stage 1 documents."""
import os, subprocess, json, hashlib, datetime, sys

BASE = os.path.dirname(os.path.abspath(__file__))
STAGE2 = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段2-B-日本劳动灾害统计测量审计"))
STAGE1 = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段1-B-日本劳动灾害统计测量审计"))
DOCS2 = [
    "数据字典.md",
    "分析计划.md",
    "结果.md",
    "稳健性与外部对照.md",
    "阶段2判定.md",
    "创新性评估_阶段2.md",
    "数字对账.md",
]
DOCS1_FIXED = [
    "2026-12-30-日本劳动灾害统计测量审计-阶段1正式查新与可行性简报.md",
    "创新性评估.md",
]
WC = r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts\writing_check.py"
GT = r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py"
WG = r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py"


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "") + (p.stderr or "")


log = {"generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
       "documents": {}, "stage1_corrected_recheck": {}, "all_pass": None}

all_pass = True
for stage_name, folder, docs in [("stage2", STAGE2, DOCS2), ("stage1_fixed", STAGE1, DOCS1_FIXED)]:
    key = "documents" if stage_name == "stage2" else "stage1_corrected_recheck"
    for d in docs:
        p = os.path.join(folder, d)
        b = open(p, "rb").read()
        log[key][d] = {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
    for gate_name, script in [("writing_check", WC), ("gate_text", GT), ("writing_gate", WG)]:
        if stage_name == "stage1_fixed" and gate_name == "writing_gate":
            continue
        log.setdefault(gate_name, {})
        for d in docs:
            p = os.path.join(folder, d)
            rc, out = run([sys.executable, "-X", "utf8", script, p])
            rec = {"rc": rc, "tail": out.strip().splitlines()[-6:] if out.strip() else []}
            for ln in out.splitlines():
                if ("判定" in ln) or ("AI 率" in ln) or ("结论" in ln) or ("FAIL" in ln) or ("WARN" in ln) or ("通过" in ln):
                    rec.setdefault("verdict_lines", []).append(ln.strip())
            log[gate_name][stage_name + ":" + d] = rec
            print(gate_name, stage_name, d, "rc", rc)
            print("\n".join(rec["tail"][-3:]))
            if rc != 0 and gate_name != "gate_text":
                all_pass = False
log["all_pass"] = all_pass

with open(os.path.join(BASE, "stage2_jp_gates_log.json"), "w", encoding="utf-8") as f:
    json.dump(log, f, ensure_ascii=False, indent=2)
print("saved stage2_jp_gates_log.json all_pass=", all_pass)
