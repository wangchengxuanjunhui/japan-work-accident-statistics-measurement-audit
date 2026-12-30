# -*- coding: utf-8 -*-
"""Launch Gate B v2 re-review vendor calls in parallel for the Japan audit (v0.3).
  deepseek  deepseek deepseek-v4-pro                 adversarial re-review
  kimi      siliconflow Pro/moonshotai/Kimi-K2.6     independent re-review
  glm       siliconflow zai-org/GLM-5.3              verification re-review
  seed      siliconflow ByteDance-Seed/Seed-OSS-36B-Instruct  NEW vendor independent"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STAGE3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-日本劳动灾害统计测量审计")
RUN = HERE / "run_gateB_vendor_jp.py"
SPECS = [
    ("deepseek", "deepseek", "deepseek-v4-pro", "gateB_jp_v2_prompt_deepseek.txt",
     "gateB_jp_v2_deepseek_raw.json", 64000, 2400),
    ("kimi", "siliconflow", "Pro/moonshotai/Kimi-K2.6", "gateB_jp_v2_prompt_kimi.txt",
     "gateB_jp_v2_kimi_raw.json", 16000, 2400),
    ("glm", "siliconflow", "zai-org/GLM-5.3", "gateB_jp_v2_prompt_glm.txt",
     "gateB_jp_v2_glm_raw.json", 32000, 2400),
    ("seed", "siliconflow", "ByteDance-Seed/Seed-OSS-36B-Instruct", "gateB_jp_v2_prompt_seed.txt",
     "gateB_jp_v2_seed_raw.json", 16000, 1800),
]
procs = []
for key, prov, model, pf, out, mt, to in SPECS:
    log = open(STAGE3 / (f"gateB_jp_v2_{key}_run.log"), "w", encoding="utf-8")
    err = open(STAGE3 / (f"gateB_jp_v2_{key}_run.log.err"), "w", encoding="utf-8")
    p = subprocess.Popen([sys.executable, str(RUN), prov, model, str(HERE / pf), str(STAGE3 / out), str(mt), str(to),
                          "0.2"], stdout=log, stderr=err, cwd=str(STAGE3))
    procs.append((key, p, log, err))
    print("started", key, prov, model, flush=True)
for key, p, log, err in procs:
    rc = p.wait()
    log.close()
    err.close()
    print("done", key, "rc", rc, flush=True)
print("ALL DONE", flush=True)
