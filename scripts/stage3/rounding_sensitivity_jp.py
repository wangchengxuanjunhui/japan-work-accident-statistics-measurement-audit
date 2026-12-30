# -*- coding: utf-8 -*-
"""Rounding sensitivity for implied denominators reconstructed from four-decimal published
rates (Japan MHLW measurement audit). Reports both designs flagged in Gate B v2:
(a) one rate at a time (each printed rate perturbed by +/-0.00005, others at printed value);
(b) joint worst case (all rates in the comparison perturbed freely within +/-0.00005, corners).
Offline, reads the stage 2 rates panel only."""
import itertools
import json
import math
import sys
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
S2 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段2-B-日本劳动灾害统计测量审计")
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-日本劳动灾害统计测量审计")
df = pd.read_csv(S2 / "jp_rates_panel_2014_2024.csv").set_index("year")
EPS = 0.00005
out = {"eps": EPS, "designs": ["one_at_a_time", "joint_corners"], "years": {}, "decomposition": {}}

for y in range(2014, 2025):
    r0 = float(df.loc[y, "rate_senninritsu_per_1000"])
    r1 = float(df.loc[y, "rate_dosuritsu_per_million_hours"])
    inj = float(df.loc[y, "injuries_excluding_covid"])
    out["years"][str(y)] = {
        "implied_workers_thousand_nominal": round(inj / r0, 1),
        "implied_workers_thousand_range": [round(inj / (r0 + EPS), 1), round(inj / (r0 - EPS), 1)],
        "implied_hours_million_nominal": round(inj / r1, 1),
        "implied_hours_million_range": [round(inj / (r1 + EPS), 1), round(inj / (r1 - EPS), 1)],
    }


def pct(a, b):
    return (a / b - 1.0) * 100.0


r20_s, r21_s = float(df.loc[2020, "rate_senninritsu_per_1000"]), float(df.loc[2021, "rate_senninritsu_per_1000"])
r19_s = float(df.loc[2019, "rate_senninritsu_per_1000"])
r19_d, r20_d, r21_d = (float(df.loc[y, "rate_dosuritsu_per_million_hours"]) for y in (2019, 2020, 2021))
i19, i20, i21 = (float(df.loc[y, "injuries_excluding_covid"]) for y in (2019, 2020, 2021))


def rng(fn, n_rates):
    """fn takes delta tuple. one-at-a-time: each rate +/-eps separately. joint: all corners."""
    oat = [fn(tuple(0.0 for _ in range(n_rates)))]
    for j in range(n_rates):
        for d in (-EPS, EPS):
            tv = [0.0] * n_rates
            tv[j] = d
            oat.append(fn(tuple(tv)))
    joint = [fn(tup) for tup in itertools.product((-EPS, EPS), repeat=n_rates)]
    return {"nominal": round(fn(tuple(0.0 for _ in range(n_rates))), 3),
            "one_at_a_time": [round(min(oat), 3), round(max(oat), 3)],
            "joint_corners": [round(min(joint), 3), round(max(joint), 3)]}


# 2021: order (r21_s, r20_s, r21_d, r20_d)
simple_diff = lambda t: pct(r21_d + t[2], r20_d + t[3]) - pct(r21_s + t[0], r20_s + t[1])
log_contrib = lambda t: 100.0 * (math.log((r21_d + t[2]) / (r20_d + t[3])) - math.log((r21_s + t[0]) / (r20_s + t[1])))
hours21 = lambda t: pct(i21 / (r21_d + t[0]), i20 / (r20_d + t[1]))
# implied workers 2021/2020 ratio uses only senninritsu (r21_s, r20_s)
workers21 = lambda t: pct(i21 / (r21_s + t[0]), i20 / (r20_s + t[1]))
out["decomposition"]["2021"] = {
    "injuries_chg_pct": round(pct(i21, i20), 2),
    "senninritsu_chg_pct": round(pct(r21_s, r20_s), 2),
    "dosuritsu_chg_pct": round(pct(r21_d, r20_d), 2),
    "implied_hours_chg_pct": rng(hours21, 2),
    "implied_workers_chg_pct": rng(workers21, 2),
    "simple_diff_pp": rng(simple_diff, 4),
    "log_contrib_pp": rng(log_contrib, 4),
}

# 2020: (r20_s, r19_s, r20_d, r19_d)
out["decomposition"]["2020"] = {
    "injuries_chg_pct": round(pct(i20, i19), 2),
    "senninritsu_chg_pct": round(pct(r20_s, r19_s), 2),
}
# 2-rate views for the 2020 rates (r20_d, r19_d)
def rng2(fn):
    oat = [fn(0.0, 0.0)]
    for a in (-EPS, EPS):
        oat.append(fn(a, 0.0)); oat.append(fn(0.0, a))
    joint = [fn(a, b) for a in (-EPS, EPS) for b in (-EPS, EPS)]
    return {"nominal": round(fn(0.0, 0.0), 3), "one_at_a_time": [round(min(oat), 3), round(max(oat), 3)],
            "joint_corners": [round(min(joint), 3), round(max(joint), 3)]}
out["decomposition"]["2020"]["dosuritsu_chg_pct"] = rng2(lambda a, b: pct(r20_d + a, r19_d + b))
out["decomposition"]["2020"]["implied_hours_chg_pct"] = rng2(lambda a, b: pct(i20 / (r20_d + a), i19 / (r19_d + b)))

s14, s24 = float(df.loc[2014, "rate_senninritsu_per_1000"]), float(df.loc[2024, "rate_senninritsu_per_1000"])
d14, d24 = float(df.loc[2014, "rate_dosuritsu_per_million_hours"]), float(df.loc[2024, "rate_dosuritsu_per_million_hours"])
i14, i24 = float(df.loc[2014, "injuries_excluding_covid"]), float(df.loc[2024, "injuries_excluding_covid"])
out["endpoint_2014_2024"] = {
    "senninritsu_chg_pct": round(pct(s24, s14), 2),
    "dosuritsu_chg_pct": round(pct(d24, d14), 2),
    "implied_workers_chg_pct": round(pct(i24 / s24, i14 / s14), 2),
    "implied_hours_chg_pct": round(pct(i24 / d24, i14 / d14), 2),
    "implied_workers_2014_thousand_range": out["years"]["2014"]["implied_workers_thousand_range"],
    "implied_hours_2014_million_range": out["years"]["2014"]["implied_hours_million_range"],
    "implied_workers_2024_thousand_range": out["years"]["2024"]["implied_workers_thousand_range"],
    "implied_hours_2024_million_range": out["years"]["2024"]["implied_hours_million_range"],
}
(S3 / "stage3_v04_rounding_sensitivity_jp.json").write_text(json.dumps(out, ensure_ascii=False, indent=2),
                                                            encoding="utf-8", newline="\n")
print(json.dumps(out["decomposition"], ensure_ascii=False, indent=2))
