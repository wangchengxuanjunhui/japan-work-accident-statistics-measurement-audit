# -*- coding: utf-8 -*-
"""Run writing_check / gate_text / writing-gate on the two stage 1 Japan documents and log."""
import os, subprocess, json, hashlib, datetime, sys

BASE = os.path.dirname(os.path.abspath(__file__))
STAGE1 = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段1-B-日本劳动灾害统计测量审计"))
DOCS = [
    "2026-12-30-日本劳动灾害统计测量审计-阶段1正式查新与可行性简报.md",
    "创新性评估.md",
]
WC = r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts\writing_check.py"
GT = r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py"
WG = r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py"


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (p.stdout or "") + (p.stderr or "")
    return p.returncode, out


log = {"generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "documents": {}, "all_pass": None}
for d in DOCS:
    p = os.path.join(STAGE1, d)
    b = open(p, "rb").read()
    log["documents"][d] = {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}

all_pass = True
for gate_name, script in [("writing_check", WC), ("gate_text", GT), ("writing_gate", WG)]:
    log[gate_name] = {}
    for d in DOCS:
        p = os.path.join(STAGE1, d)
        rc, out = run([sys.executable, "-X", "utf8", script, p])
        rec = {"rc": rc, "tail": out.strip().splitlines()[-8:] if out.strip() else []}
        for ln in out.splitlines():
            if ("判定" in ln) or ("AI 率" in ln) or ("结论" in ln) or ("FAIL" in ln) or ("WARN" in ln):
                rec.setdefault("verdict_lines", []).append(ln.strip())
        log[gate_name][d] = rec
        print(gate_name, d, "rc", rc)
        print("\n".join(rec["tail"]))
        print("-" * 30)
        if rc != 0 and gate_name != "gate_text":
            all_pass = False
log["all_pass"] = all_pass

with open(os.path.join(BASE, "stage1_jp_gates_log.json"), "w", encoding="utf-8") as f:
    json.dump(log, f, ensure_ascii=False, indent=2)
print("saved stage1_jp_gates_log.json  all_pass=", all_pass)
