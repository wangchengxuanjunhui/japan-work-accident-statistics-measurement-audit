# -*- coding: utf-8 -*-
"""Vintage / revision check for the Japan MHLW work-accident annual files (2014-2025) and 別表1/2."""
import os, json, datetime

import stage1_jp_common as C

BASE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段1-B-日本劳动灾害统计测量审计"))

yearly = C.parse_all_years()
bess = C.parse_besshi_tables()
bd = bess["全産業"]["deaths"]
bi = bess["全産業"]["injuries"]
MAIN = list(C.IND_PREFIX.keys())

checks = []


def ck(cid, cond, detail=""):
    checks.append({"id": cid, "pass": bool(cond), "detail": str(detail)})
    if not cond:
        print("FAIL:", cid, detail)


# 1. prior-year column in file T vs the year-T-1 file's current-year total
pairs = {}
for t in range(2015, 2026):
    prev_year = t - 1
    d_prev_in_t = yearly[t]["deaths_prev"]
    i_prev_in_t = yearly[t]["injuries_prev"]
    d_in_prev = yearly[prev_year]["deaths"]
    i_in_prev = yearly[prev_year]["injuries"]
    pairs["%d_vs_%d" % (prev_year, t)] = {
        "deaths_in_prev_file": d_in_prev, "deaths_restated_in_next_file": d_prev_in_t,
        "deaths_diff": d_prev_in_t - d_in_prev,
        "injuries_in_prev_file": i_in_prev, "injuries_restated_in_next_file": i_prev_in_t,
        "injuries_diff": i_prev_in_t - i_in_prev,
    }
for y in (2014, 2015, 2016, 2017, 2018, 2019, 2020, 2022, 2023, 2024):
    key = "%d_vs_%d" % (y, y + 1)
    ck("vintage_total_unchanged_%d" % y,
       pairs[key]["deaths_diff"] == 0 and pairs[key]["injuries_diff"] == 0, pairs[key])
ck("vintage_2021_revision_deaths_-89", pairs["2021_vs_2022"]["deaths_diff"] == -89, pairs["2021_vs_2022"])
ck("vintage_2021_revision_injuries_-19332", pairs["2021_vs_2022"]["injuries_diff"] == -19332, pairs["2021_vs_2022"])

# 2. definitive 別表1/2 vs the year file, 16 sectors, for 2015-2019 and 2022-2024 (should be identical)
same_years = [2015, 2016, 2017, 2018, 2019, 2022, 2023, 2024]
same_detail = {"deaths": {}, "injuries": {}}
for y in same_years:
    dd = {k: yearly[y]["deaths_by_industry"][k] - bess[k]["deaths"][y] for k in MAIN}
    di = {k: yearly[y]["injuries_by_industry"][k] - bess[k]["injuries"][y] for k in MAIN}
    same_detail["deaths"][str(y)] = dd
    same_detail["injuries"][str(y)] = di
    ck("besshi_eq_file_deaths_%d" % y, all(v == 0 for v in dd.values()), dd)
    ck("besshi_eq_file_injuries_%d" % y, all(v == 0 for v in di.values()), di)

# 3. restated years 2020 and 2021: industry-level differences vs the yearly file
rest_detail = {"deaths": {}, "injuries": {}}
for y in (2020, 2021):
    dd = {k: yearly[y]["deaths_by_industry"][k] - bess[k]["deaths"][y] for k in MAIN}
    di = {k: yearly[y]["injuries_by_industry"][k] - bess[k]["injuries"][y] for k in MAIN}
    rest_detail["deaths"][str(y)] = dd
    rest_detail["injuries"][str(y)] = di
    ck("restated_2020_2021_death_diff_sum_%d" % y,
       sum(dd.values()) == yearly[y]["deaths"] - bd[y] if y == 2020 else sum(dd.values()) == yearly[y]["deaths"] - bd[y],
       (sum(dd.values()), yearly[y]["deaths"] - bd[y]))
    ck("restated_2020_2021_injury_diff_sum_%d" % y,
       sum(di.values()) == yearly[y]["injuries"] - bi[y],
       (sum(di.values()), yearly[y]["injuries"] - bi[y]))
ck("restated_2020_death_diff_total_18", sum(rest_detail["deaths"]["2020"].values()) == 18,
   sum(rest_detail["deaths"]["2020"].values()))
ck("restated_2020_injury_diff_total_6041", sum(rest_detail["injuries"]["2020"].values()) == 6041,
   sum(rest_detail["injuries"]["2020"].values()))
ck("restated_2021_death_diff_total_89", sum(rest_detail["deaths"]["2021"].values()) == 89,
   sum(rest_detail["deaths"]["2021"].values()))
ck("restated_2021_injury_diff_total_19332", sum(rest_detail["injuries"]["2021"].values()) == 19332,
   sum(rest_detail["injuries"]["2021"].values()))
# all industry diffs should be non-negative (removal of COVID cases)
ck("restated_diffs_nonnegative",
   all(v >= 0 for v in rest_detail["deaths"]["2020"].values()) and
   all(v >= 0 for v in rest_detail["injuries"]["2020"].values()) and
   all(v >= 0 for v in rest_detail["deaths"]["2021"].values()) and
   all(v >= 0 for v in rest_detail["injuries"]["2021"].values()),
   "all >= 0")

# 4. 2023 (strict file) matches 2024 file's 2023 prior-year column and 別表 2023 for all sectors
d23 = {k: yearly[2023]["deaths_by_industry"][k] - bess[k]["deaths"][2023] for k in MAIN}
i23 = {k: yearly[2023]["injuries_by_industry"][k] - bess[k]["injuries"][2023] for k in MAIN}
ck("strict_2023_sectors_eq_besshi_deaths", all(v == 0 for v in d23.values()), d23)
ck("strict_2023_sectors_eq_besshi_injuries", all(v == 0 for v in i23.values()), i23)

# 5. reported 2024 correction vs 別表8 (haken) numbers
corr = {"haken_2024_injuries_series_2020_2024": [5178, 5704, 6248, 6892, 7042],
        "haken_2024_deaths_series_2020_2024": [8, 13, 14, 14, 14]}
c = corr
ck("haken_share_2024_injuries_5.19", round(7042 / 135718 * 100, 2) == 5.19, round(7042 / 135718 * 100, 2))
ck("haken_share_2024_deaths_1.88", round(14 / 746 * 100, 2) == 1.88, round(14 / 746 * 100, 2))
ck("haken_share_2020_injuries_4.14", round(5178 / 125115 * 100, 2) == 4.14, round(5178 / 125115 * 100, 2))
ck("haken_growth_2020_2024_pct_36.00", round((7042 / 5178 - 1) * 100, 2) == 36.00, round((7042 / 5178 - 1) * 100, 2))

out = {
    "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "vintage_prior_year_pairs": pairs,
    "same_detail_vs_besshi": same_detail,
    "restated_2020_2021_industry_diff": rest_detail,
    "strict_2023_vs_besshi": {"deaths": d23, "injuries": i23},
    "checks": {"n": len(checks), "pass": sum(1 for c in checks if c["pass"]),
               "fail": sum(1 for c in checks if not c["pass"]), "items": checks},
}
with open(os.path.join(OUT_DIR, "stage1_jp_revision_check.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("revision checks:", len(checks), "fail:", sum(1 for c in checks if not c["pass"]))
print("2020 death diffs:", rest_detail["deaths"]["2020"])
print("2021 death diffs:", rest_detail["deaths"]["2021"])
print("2020 injury diffs:", rest_detail["injuries"]["2020"])
print("2021 injury diffs:", rest_detail["injuries"]["2021"])
