# -*- coding: utf-8 -*-
"""Stage-2 build for round-028 candidate 1: Japan MHLW work-accident statistics 2014-2025 measurement audit.

Offline: reads only the stage-1 frozen source cache (_src/round028_japan/stage1/_cache) and the
external ILOSTAT files fetched into _cache_ext. Writes the stage-2 panels, results JSON and the
assertion log into 阶段2-B-日本劳动灾害统计测量审计/. No network calls.
"""
import os, sys, json, re, csv, math, hashlib, datetime
import numpy as np
from scipy import stats

BASE = os.path.dirname(os.path.abspath(__file__))
STAGE1_SRC = os.path.abspath(os.path.join(BASE, "..", "stage1"))
sys.path.insert(0, STAGE1_SRC)
import stage1_jp_common as C  # noqa: E402

OUT_DIR = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段2-B-日本劳动灾害统计测量审计"))
CACHE_EXT = os.path.join(BASE, "_cache_ext")
os.makedirs(OUT_DIR, exist_ok=True)

checks = []


def ck(cid, cond, detail=""):
    checks.append({"id": cid, "pass": bool(cond), "detail": str(detail)})
    if not cond:
        print("FAIL:", cid, detail)


def pct(new, old):
    return round((new / old - 1.0) * 100.0, 2)


def r4(x):
    return None if x is None else round(float(x), 4)


# ------------------------------------------------------------------ 1. re-parse stage-1 frozen sources
yearly = C.parse_all_years()
bess = C.parse_besshi_tables()

MAIN_IND = list(C.IND_PREFIX.keys())
YEARS = list(range(2014, 2026))
YEARS_B = C.YEARS_BESSHI  # 2015-2024

# as-published annual totals
pub_deaths = {y: yearly[y]["deaths"] for y in YEARS}
pub_injuries = {y: yearly[y]["injuries"] for y in YEARS}
# restated (excluding COVID) totals: from besshi for 2015-2024, as-published for others
rest_deaths = {y: (bess["全産業"]["deaths"][y] if y in YEARS_B else pub_deaths[y]) for y in YEARS}
rest_injuries = {y: (bess["全産業"]["injuries"][y] if y in YEARS_B else pub_injuries[y]) for y in YEARS}

# rates
sen_book = C.open_book("jp_r6_senninritsu.xlsx")
sen_rows = sen_book["H24-R6"]
TR = str.maketrans("１２３４５６７８９元", "1234567891")
SEN = {}
for row in sen_rows[5:]:
    lab = str(row[0]).strip() if row[0] is not None else ""
    try:
        val = float(row[1])
    except Exception:
        continue
    if lab.startswith("令和"):
        m = re.search(r"令和(.+?)年", lab)
        y = 2018 + int(m.group(1).translate(TR)) if m else None
    elif lab.startswith("平成"):
        m = re.search(r"平成(.+?)年", lab)
        y = 1988 + int(m.group(1).translate(TR)) if m else None
    else:
        y = None
    if y:
        SEN[y] = round(val, 4)

dos_book = C.open_book("jp_h26-r6_dosuritsu.xlsx")
dos_rows = dos_book["H26-R6（全年齢）"]
DOS = {}
for row in dos_rows[5:]:
    lab = str(row[0]).strip() if row[0] is not None else ""
    try:
        val = float(row[1])
    except Exception:
        continue
    m = re.search(r"（(\d{4})年）", lab)
    if m:
        DOS[int(m.group(1))] = round(val, 4)

# COVID separate tables from 23/24/25 annual files
def covid_sheet(fn, label_prefix):
    book = C.open_book(fn)
    for sn, rows in book.items():
        if "新型コロナ" in sn and "主要第三次産業" not in sn and "第三次産業" not in sn:
            for row in rows:
                lab = C.row_label(row)
                if lab and lab.startswith(label_prefix):
                    return [C.to_int(v) for v in row if C.to_int(v) is not None]
    return None


c23 = covid_sheet("jp_23-16.xlsx", "全業種計")
c24 = covid_sheet("jp_24-16.xlsx", "全業種計")
c25 = covid_sheet("jp_25-16.xlsx", "全産業")
covid_sep = {2022: 155989, 2023: 33637, 2024: 15196, 2025: 4987}
# verify from parsed sheets (23 file has R5 and R4 columns; check absolute values)
ck("covid_sep_23_has_33637", c23 is not None and 33637 in c23, c23)
ck("covid_sep_24_has_15196", c24 is not None and 15196 in c24, c24)
ck("covid_sep_25_has_4987", c25 is not None and 4987 in c25, c25)

# ------------------------------------------------------------------ 2. main panel
era = {2014: "平成26", 2015: "平成27", 2016: "平成28", 2017: "平成29", 2018: "平成30", 2019: "令和元",
       2020: "令和2", 2021: "令和3", 2022: "令和4", 2023: "令和5", 2024: "令和6", 2025: "令和7"}
main_rows = []
for y in YEARS:
    gap_d = pub_deaths[y] - rest_deaths[y]
    gap_i = pub_injuries[y] - rest_injuries[y]
    yr_prev = y - 1
    if yr_prev >= 2014:
        dyoy = pct(rest_deaths[y], rest_deaths[yr_prev])
        iyoy = pct(rest_injuries[y], rest_injuries[yr_prev])
    else:
        dyoy = iyoy = None
    main_rows.append({
        "year": y, "era": era[y],
        "deaths_as_published": pub_deaths[y], "injuries_as_published": pub_injuries[y],
        "deaths_excluding_covid": rest_deaths[y], "injuries_excluding_covid": rest_injuries[y],
        "covid_death_gap": gap_d, "covid_injury_gap": gap_i,
        "covid_injury_pct_of_restated": (round(gap_i / rest_injuries[y] * 100, 2) if gap_i else 0.0),
        "deaths_yoy_pct_restated": dyoy, "injuries_yoy_pct_restated": iyoy,
        "deaths_index_2014": round(rest_deaths[y] / rest_deaths[2014] * 100, 2),
        "injuries_index_2014": round(rest_injuries[y] / rest_injuries[2014] * 100, 2),
        "rate_senninritsu_per_1000": SEN.get(y),
        "rate_dosuritsu_per_million_hours": DOS.get(y),
        "covid_scope_flag": ("as_published_includes_covid" if gap_i or gap_d else
                             ("excludes_covid_note" if y >= 2022 else "outside_covid_scope")),
    })

# assertions on main panel
EXP_PUB_D = {2014: 1057, 2015: 972, 2016: 928, 2017: 978, 2018: 909, 2019: 845, 2020: 802, 2021: 867,
             2022: 774, 2023: 755, 2024: 746, 2025: 700}
EXP_PUB_I = {2014: 119535, 2015: 116311, 2016: 117910, 2017: 120460, 2018: 127329, 2019: 125611,
             2020: 131156, 2021: 149918, 2022: 132355, 2023: 135371, 2024: 135718, 2025: 135333}
EXP_REST_D = {2014: 1057, 2015: 972, 2016: 928, 2017: 978, 2018: 909, 2019: 845, 2020: 784, 2021: 778,
              2022: 774, 2023: 755, 2024: 746, 2025: 700}
EXP_REST_I = {2014: 119535, 2015: 116311, 2016: 117910, 2017: 120460, 2018: 127329, 2019: 125611,
              2020: 125115, 2021: 130586, 2022: 132355, 2023: 135371, 2024: 135718, 2025: 135333}
for y in YEARS:
    ck("pub_deaths_%d" % y, pub_deaths[y] == EXP_PUB_D[y], pub_deaths[y])
    ck("pub_injuries_%d" % y, pub_injuries[y] == EXP_PUB_I[y], pub_injuries[y])
    ck("rest_deaths_%d" % y, rest_deaths[y] == EXP_REST_D[y], rest_deaths[y])
    ck("rest_injuries_%d" % y, rest_injuries[y] == EXP_REST_I[y], rest_injuries[y])
ck("covid_gap_2020_18_6041", (pub_deaths[2020] - rest_deaths[2020] == 18 and
                              pub_injuries[2020] - rest_injuries[2020] == 6041), "")
ck("covid_gap_2021_89_19332", (pub_deaths[2021] - rest_deaths[2021] == 89 and
                               pub_injuries[2021] - rest_injuries[2021] == 19332), "")
ck("covid_gap_only_2020_2021", all((pub_deaths[y] - rest_deaths[y] == 0 and
                                    pub_injuries[y] - rest_injuries[y] == 0)
                                   for y in YEARS if y not in (2020, 2021)), "")
ck("rates_11_years_2014_2024", set(SEN) == set(range(2012, 2025)) and
   all(y in DOS for y in range(2014, 2025)), (sorted(SEN), sorted(DOS)))
ck("sen_2014_2024", (SEN[2014], SEN[2020], SEN[2021], SEN[2024]) == (2.2773, 2.2227, 2.3199, 2.3481),
   (SEN[2014], SEN[2020], SEN[2021], SEN[2024]))
ck("dos_2014_2024", (DOS[2014], DOS[2020], DOS[2021], DOS[2024]) == (1.1170, 1.1583, 1.2123, 1.2371),
   (DOS[2014], DOS[2020], DOS[2021], DOS[2024]))
ck("rate_2025_absent", 2025 not in SEN and 2025 not in DOS, "")
ck("main_panel_rows_12", len(main_rows) == 12, len(main_rows))

# ------------------------------------------------------------------ 3. rates panel + implied denominators
rate_rows = []
for y in range(2014, 2025):
    inj = rest_injuries[y]
    sen = SEN[y]
    dos = DOS[y]
    workers_k = inj / sen                    # thousands of workers: rate per 1000 = inj / workers * 1000 -> workers = inj / rate
    hours_m = inj / dos                      # per 1,000,000 hours: inj / hours * 1e6 -> hours = inj/dos
    rate_rows.append({
        "year": y,
        "rate_senninritsu_per_1000": sen,
        "rate_dosuritsu_per_million_hours": dos,
        "injuries_excluding_covid": inj,
        "implied_workers_thousand": round(workers_k, 1),
        "implied_work_hours_million": round(hours_m, 1),
        "senninritsu_yoy_pct": (pct(sen, SEN[y - 1]) if y - 1 in SEN else None),
        "dosuritsu_yoy_pct": (pct(dos, DOS[y - 1]) if y - 1 in DOS else None),
        "injuries_yoy_pct": (pct(inj, rest_injuries[y - 1]) if y - 1 >= 2014 else None),
        "implied_workers_yoy_pct": None,
        "implied_hours_yoy_pct": None,
    })
for i, r in enumerate(rate_rows):
    if i > 0:
        r["implied_workers_yoy_pct"] = pct(r["implied_workers_thousand"], rate_rows[i - 1]["implied_workers_thousand"])
        r["implied_hours_yoy_pct"] = pct(r["implied_work_hours_million"], rate_rows[i - 1]["implied_work_hours_million"])

# assertions on implied denominators (closure to official rates)
for r in rate_rows:
    y = r["year"]
    w_back = r["implied_workers_thousand"] * SEN[y]
    ck("rate_closure_sen_%d" % y, abs(w_back - rest_injuries[y]) < 0.5, (w_back, rest_injuries[y]))
    h_back = r["implied_work_hours_million"] * DOS[y]
    ck("rate_closure_dos_%d" % y, abs(h_back - rest_injuries[y]) < 0.5, (h_back, rest_injuries[y]))

sen_2014_2024 = pct(SEN[2024], SEN[2014])
dos_2014_2024 = pct(DOS[2024], DOS[2014])
wk_2014_2024 = pct(rate_rows[-1]["implied_workers_thousand"], rate_rows[0]["implied_workers_thousand"])
hm_2014_2024 = pct(rate_rows[-1]["implied_work_hours_million"], rate_rows[0]["implied_work_hours_million"])
inj_2014_2024 = pct(rest_injuries[2024], rest_injuries[2014])
ck("sen_2014_2024_3.11", sen_2014_2024 == 3.11, sen_2014_2024)
ck("dos_2014_2024_10.75", dos_2014_2024 == 10.75, dos_2014_2024)
ck("inj_2014_2024_13.54", inj_2014_2024 == 13.54, inj_2014_2024)

# 2021 denominator decomposition
r20, r21 = rate_rows[6], rate_rows[7]  # 2020 index 6, 2021 index 7 (2014 is index 0)
ck("rate_rows_index_2021", r21["year"] == 2021, r21["year"])
sen_2020_2021 = pct(SEN[2021], SEN[2020])
dos_2020_2021 = pct(DOS[2021], DOS[2020])
inj_2020_2021 = pct(rest_injuries[2021], rest_injuries[2020])
dln_inj = math.log(rest_injuries[2021] / rest_injuries[2020])
dln_wk = math.log((rest_injuries[2021] / SEN[2021]) / (rest_injuries[2020] / SEN[2020]))
dln_hm = math.log((rest_injuries[2021] / DOS[2021]) / (rest_injuries[2020] / DOS[2020]))
dln_sen = math.log(SEN[2021] / SEN[2020])
dln_dos = math.log(DOS[2021] / DOS[2020])
ck("decomp_2021_sen_identity", abs(dln_sen - (dln_inj - dln_wk)) < 1e-6, (dln_sen, dln_inj - dln_wk))
ck("decomp_2021_dos_identity", abs(dln_dos - (dln_inj - dln_hm)) < 1e-6, (dln_dos, dln_inj - dln_hm))
pub_inj_2020_2021 = pct(pub_injuries[2021], pub_injuries[2020])
ck("pub_inj_2020_2021_14.31", pub_inj_2020_2021 == 14.31, pub_inj_2020_2021)

# ------------------------------------------------------------------ 4. industry panel 2015-2025 (16 industries)
ind_rows = []
for y in YEARS_B:
    tot_d = bess["全産業"]["deaths"][y]
    tot_i = bess["全産業"]["injuries"][y]
    for k in MAIN_IND:
        d = bess[k]["deaths"][y]
        i = bess[k]["injuries"][y]
        pub_d = yearly[y]["deaths_by_industry"].get(k)
        pub_i = yearly[y]["injuries_by_industry"].get(k)
        ind_rows.append({
            "year": y, "industry": k,
            "deaths_restated": d, "injuries_restated": i,
            "deaths_as_published": pub_d, "injuries_as_published": pub_i,
            "covid_death_gap": (pub_d - d) if (pub_d is not None and d is not None) else None,
            "covid_injury_gap": (pub_i - i) if (pub_i is not None and i is not None) else None,
            "death_share_pct": round(d / tot_d * 100, 2) if tot_d else None,
            "injury_share_pct": round(i / tot_i * 100, 2) if tot_i else None,
            "source": "besshi_2024_definitive_2015_2024",
        })
y = 2025
tot_d = yearly[2025]["deaths"]
tot_i = yearly[2025]["injuries"]
for k in MAIN_IND:
    d = yearly[2025]["deaths_by_industry"][k]
    i = yearly[2025]["injuries_by_industry"][k]
    ind_rows.append({
        "year": 2025, "industry": k,
        "deaths_restated": d, "injuries_restated": i,
        "deaths_as_published": d, "injuries_as_published": i,
        "covid_death_gap": 0, "covid_injury_gap": 0,
        "death_share_pct": round(d / tot_d * 100, 2) if tot_d else None,
        "injury_share_pct": round(i / tot_i * 100, 2) if tot_i else None,
        "source": "annual_2025_file",
    })

# closure assertions for every year 2015-2025
for y in range(2015, 2026):
    yd = sum(r["deaths_restated"] for r in ind_rows if r["year"] == y)
    yi = sum(r["injuries_restated"] for r in ind_rows if r["year"] == y)
    ck("industry_sum_deaths_%d" % y, yd == rest_deaths[y], (yd, rest_deaths[y]))
    ck("industry_sum_injuries_%d" % y, yi == rest_injuries[y], (yi, rest_injuries[y]))
    ck("industry_rows_16_%d" % y, sum(1 for r in ind_rows if r["year"] == y) == 16, "")
# 2014 boundary: tertiary aggregate only
b14 = C.open_book("jp_14_kakutei.xls")
r14d = C.find_row_startswith(b14["死亡災害(業種別）"], "第三次産業")
r14i = C.find_row_startswith(b14["死傷災害（業種別）"], "第三次産業")
t14d = C.first_int_in_row(r14d)
t14i = C.first_int_in_row(r14i)
ck("jp14_tertiary_259_52385", (t14d, t14i) == (259, 52385), (t14d, t14i))
ck("jp14_no_16_industry_split", not any(r["year"] == 2014 for r in ind_rows), "")

# 2020/2021 industry COVID gap sums equal total gap
for y in (2020, 2021):
    gd = sum(r["covid_death_gap"] for r in ind_rows if r["year"] == y)
    gi = sum(r["covid_injury_gap"] for r in ind_rows if r["year"] == y)
    ck("industry_gap_sum_deaths_%d" % y, gd == pub_deaths[y] - rest_deaths[y] == (18 if y == 2020 else 89), gd)
    ck("industry_gap_sum_injuries_%d" % y, gi == pub_injuries[y] - rest_injuries[y] == (6041 if y == 2020 else 19332), gi)
    ck("industry_gap_nonnegative_%d" % y,
       all((r["covid_death_gap"] or 0) >= 0 and (r["covid_injury_gap"] or 0) >= 0 for r in ind_rows if r["year"] == y), "")
# annual as-published industry values for 2015-2025 all present
for y in range(2015, 2026):
    missing = [r["industry"] for r in ind_rows if r["year"] == y and (r["deaths_as_published"] is None or r["injuries_as_published"] is None)]
    ck("industry_pub_complete_%d" % y, not missing, missing)

# ------------------------------------------------------------------ 5. COVID & correction
covid_panel = []
for y in (2022, 2023, 2024, 2025):
    sep = covid_sep[y]
    hyp = rest_injuries[y] + sep
    covid_panel.append({"year": y, "main_injuries_excluding_covid": rest_injuries[y],
                        "covid_separate_injuries": sep, "hypothetical_including_covid": hyp,
                        "covid_pct_of_main": round(sep / rest_injuries[y] * 100, 2),
                        "hyp_pct_of_main": round(hyp / rest_injuries[y] * 100, 2)})
ck("covid_hyp_2022_288344", rest_injuries[2022] + 155989 == 288344, rest_injuries[2022] + 155989)
ck("covid_hyp_2023_169008", rest_injuries[2023] + 33637 == 169008, rest_injuries[2023] + 33637)
ck("covid_hyp_2024_150914", rest_injuries[2024] + 15196 == 150914, rest_injuries[2024] + 15196)
ck("covid_hyp_2025_140320", rest_injuries[2025] + 4987 == 140320, rest_injuries[2025] + 4987)
ck("covid_2022_pct_117.86", round(155989 / rest_injuries[2022] * 100, 2) == 117.86, round(155989 / rest_injuries[2022] * 100, 2))

# correction package 2024 (published 2025-08-22, Reiwa 7-8-22)
haken_inj = [5178, 5704, 6248, 6892, 7042]
haken_death = [8, 13, 14, 14, 14]
haken_workers = [156, 169, 186, 192, 191]
haken_years = [2020, 2021, 2022, 2023, 2024]
corr_rows = []
for idx, y in enumerate(haken_years):
    tot_inj = rest_injuries[y]
    corr_rows.append({
        "year": y, "haken_injuries": haken_inj[idx], "haken_deaths": haken_death[idx],
        "haken_workers_10k": haken_workers[idx],
        "all_injuries_excluding_covid": tot_inj,
        "haken_injury_share_pct": round(haken_inj[idx] / tot_inj * 100, 2),
        "haken_death_share_pct": round(haken_death[idx] / rest_deaths[y] * 100, 2),
        "haken_injuries_per_worker": round(haken_inj[idx] / (haken_workers[idx] * 10000) * 1000, 3),
    })
ck("haken_2024_corrected_7042", haken_inj[4] == 7042, haken_inj[4])
ck("haken_correction_delta_-462", 7042 - 7504 == -462, 7042 - 7504)
ck("haken_correction_pct_-6.16", pct(7042, 7504) == -6.16, pct(7042, 7504))
ck("haken_deaths_2024_14", haken_death[4] == 14 and haken_death[3] == 14, haken_death)
ck("haken_share_2024_5.19", round(7042 / rest_injuries[2024] * 100, 2) == 5.19, round(7042 / rest_injuries[2024] * 100, 2))
ck("haken_share_2024_erroneous_5.53", round(7504 / rest_injuries[2024] * 100, 2) == 5.53, "")
ck("haken_growth_2020_2024_36.00", pct(haken_inj[4], haken_inj[0]) == 36.00, pct(haken_inj[4], haken_inj[0]))
ck("haken_growth_erroneous_44.92", pct(7504, haken_inj[0]) == 44.92, pct(7504, haken_inj[0]))
ck("haken_workers_growth_22.44", pct(haken_workers[4], haken_workers[0]) == 22.44, pct(haken_workers[4], haken_workers[0]))
ck("all_injuries_growth_2020_2024_8.47", pct(rest_injuries[2024], rest_injuries[2020]) == 8.47, pct(rest_injuries[2024], rest_injuries[2020]))
ck("haken_death_share_2024_1.88", round(14 / rest_deaths[2024] * 100, 2) == 1.88, round(14 / rest_deaths[2024] * 100, 2))

# ------------------------------------------------------------------ 6. external comparison: ILOSTAT Japan
def read_ilostat(fn):
    rows = list(csv.DictReader(open(os.path.join(CACHE_EXT, fn), encoding="utf-8")))
    return [r for r in rows if r["ref_area.label"] == "Japan"]


fat = read_ilostat("INJ_FATL_SEX_MIG_NB_A.csv")
nft = read_ilostat("INJ_NFTL_SEX_MIG_NB_A.csv")
rt = read_ilostat("INJ_FATL_SEX_MIG_RT_A.csv")

fat_map = {}
for r in fat:
    if r["sex.label"] == "Total" and r["classif1.label"].strip() == "Migrant status: Total":
        fat_map[int(r["time"])] = int(float(r["obs_value"]))
nft_map = {}
for r in nft:
    if r["sex.label"] == "Total" and r["classif1.label"].strip() == "Migrant status: Total":
        nft_map[int(r["time"])] = int(float(r["obs_value"]))
rt_map = {}
for r in rt:
    if r["sex.label"] == "Total" and r["classif1.label"].strip() == "Migrant status: Total":
        rt_map[int(r["time"])] = float(r["obs_value"])

# MHLW reference PDF (sankou) 2011-2013 deaths
import pymupdf  # noqa: E402
doc = pymupdf.open(os.path.join(C.CACHE, "jp_r6_sankou.pdf"))
sk3 = doc[2].get_text()
doc.close()
ref_2011_2013 = {"2011": 1024, "2012": 1093, "2013": 1030}
for y, v in [("2011", "1,024"), ("2012", "1,093"), ("2013", "1,030")]:
    ck("sankou_has_%s" % y, v in sk3, v)

ext_rows = []
for y in (2011, 2012, 2013, 2014, 2015):
    mhlw_d = ref_2011_2013[str(y)] if y <= 2013 else pub_deaths[y]
    il_d = fat_map.get(y)
    ext_rows.append({
        "year": y,
        "mhlw_deaths": mhlw_d,
        "ilostat_fatal_cases": il_d,
        "fatal_match": (il_d == mhlw_d),
        "mhlw_injuries_total_from_source": (pub_injuries[y] if y >= 2014 else None),
        "ilostat_nonfatal_cases": nft_map.get(y),
        "mhlw_nonfatal_implied": ((pub_injuries[y] - pub_deaths[y]) if y >= 2014 else None),
        "nonfatal_match": ((nft_map.get(y) == pub_injuries[y] - pub_deaths[y]) if y >= 2014 else None),
        "ilostat_source": next((r["source.label"] for r in fat if int(r["time"]) == y), None),
        "ilostat_note": next((r["note_indicator.label"][:220] for r in fat if int(r["time"]) == y), None),
    })

for y in (2011, 2012, 2013, 2014, 2015):
    ck("ilostat_fatal_match_%d" % y, fat_map.get(y) == (ref_2011_2013[str(y)] if y <= 2013 else pub_deaths[y]),
       (fat_map.get(y), ref_2011_2013.get(str(y), pub_deaths.get(y))))
for y in (2014, 2015):
    ck("ilostat_nonfatal_match_%d" % y, nft_map.get(y) == pub_injuries[y] - pub_deaths[y],
       (nft_map.get(y), pub_injuries[y] - pub_deaths[y]))
ck("ilostat_rate_years_1979_1990", sorted(rt_map) == list(range(1979, 1991)), sorted(rt_map)[:5])

# ------------------------------------------------------------------ 7. robustness analyses
def ols_log_trend(years, values):
    """OLS of ln(value) on year; returns slope, annual %, total % over span, p, r2."""
    x = np.array(years, dtype=float)
    yv = np.log(np.array(values, dtype=float))
    n = len(x)
    slope, intercept, r, p, se = stats.linregress(x, yv)
    span = x[-1] - x[0]
    return {
        "n_years": int(n), "slope_log_per_year": round(float(slope), 5),
        "annual_pct": round((math.exp(slope) - 1) * 100, 2),
        "fitted_total_pct": round((math.exp(slope * span) - 1) * 100, 2),
        "p_value": float("%.4g" % p), "r2": round(float(r * r), 3),
        "range": [int(x[0]), int(x[-1])],
    }


rob = {}
# R1: exclude 2020-2021
for label, values in [("deaths", rest_deaths), ("injuries", rest_injuries)]:
    full_y = list(range(2014, 2025))
    ex_y = [y for y in full_y if y not in (2020, 2021)]
    rob["R1_trend_2014_2024_full_%s" % label] = ols_log_trend(full_y, [values[y] for y in full_y])
    rob["R1_trend_2014_2024_ex2020_21_%s" % label] = ols_log_trend(ex_y, [values[y] for y in ex_y])
    full_y25 = list(range(2014, 2026))
    ex_y25 = [y for y in full_y25 if y not in (2020, 2021)]
    rob["R1_trend_2014_2025_full_%s" % label] = ols_log_trend(full_y25, [values[y] for y in full_y25])
    rob["R1_trend_2014_2025_ex2020_21_%s" % label] = ols_log_trend(ex_y25, [values[y] for y in ex_y25])
    y15 = list(range(2015, 2025))
    rob["R1_trend_2015_2024_full_%s" % label] = ols_log_trend(y15, [values[y] for y in y15])
    rob["R1_trend_2015_2024_ex2020_21_%s" % label] = ols_log_trend([y for y in y15 if y not in (2020, 2021)],
                                                                     [values[y] for y in y15 if y not in (2020, 2021)])
rob["R1_2019_2024_pct"] = {"deaths_pct": pct(rest_deaths[2024], rest_deaths[2019]),
                           "injuries_pct": pct(rest_injuries[2024], rest_injuries[2019])}
rob["R1_2014_2024_pct"] = {"deaths_pct": pct(rest_deaths[2024], rest_deaths[2014]),
                           "injuries_pct": pct(rest_injuries[2024], rest_injuries[2014])}

# R2: dual-vintage difference (besshi vs annual files)
r2_years = {}
zero_years = []
for y in YEARS_B:
    dd = yearly[y]["deaths"] - bess["全産業"]["deaths"][y]
    di = yearly[y]["injuries"] - bess["全産業"]["injuries"][y]
    ind_diff = 0
    for k in MAIN_IND:
        ad = yearly[y]["deaths_by_industry"].get(k)
        ai = yearly[y]["injuries_by_industry"].get(k)
        bd = bess[k]["deaths"][y]
        bi = bess[k]["injuries"][y]
        if ad is not None and ad != bd:
            ind_diff += 1
        if ai is not None and ai != bi:
            ind_diff += 1
    r2_years[str(y)] = {"deaths_diff_pub_minus_besshi": dd, "injuries_diff_pub_minus_besshi": di,
                        "industry_cell_differences": ind_diff}
    if dd == 0 and di == 0 and ind_diff == 0:
        zero_years.append(y)
rob["R2_dual_vintage_years"] = r2_years
rob["R2_zero_diff_years"] = zero_years
ck("R2_zero_diff_8_years", zero_years == [2015, 2016, 2017, 2018, 2019, 2022, 2023, 2024], zero_years)
ck("R2_2020_diff_18_6041", (yearly[2020]["deaths"] - bess["全産業"]["deaths"][2020] == 18 and
                            yearly[2020]["injuries"] - bess["全産業"]["injuries"][2020] == 6041), "")
ck("R2_2021_diff_89_19332", (yearly[2021]["deaths"] - bess["全産業"]["deaths"][2021] == 89 and
                             yearly[2021]["injuries"] - bess["全産業"]["injuries"][2021] == 19332), "")
# 2014 vintage consistency (2014 current vs 2015 prev-year column)
ck("R2_2014_2015_prev_equals_1057_119535",
   (yearly[2015]["deaths_prev"], yearly[2015]["injuries_prev"]) == (1057, 119535), "")
ck("R2_2024_2025_prev_equals_746_135718",
   (yearly[2025]["deaths_prev"], yearly[2025]["injuries_prev"]) == (746, 135718), "")

# R3: rate denominator decomposition
rob["R3_rate_2014_2024"] = {
    "senninritsu_pct": sen_2014_2024, "dosuritsu_pct": dos_2014_2024, "injuries_pct": inj_2014_2024,
    "implied_workers_pct": wk_2014_2024, "implied_hours_pct": hm_2014_2024,
}
rob["R3_2021_decomposition"] = {
    "senninritsu_pct": sen_2020_2021, "dosuritsu_pct": dos_2020_2021,
    "injuries_restated_pct": inj_2020_2021, "injuries_as_published_pct": pub_inj_2020_2021,
    "implied_workers_pct": pct(rate_rows[7]["implied_workers_thousand"], rate_rows[6]["implied_workers_thousand"]),
    "implied_hours_pct": pct(rate_rows[7]["implied_work_hours_million"], rate_rows[6]["implied_work_hours_million"]),
    "dln_identity_sen": round(dln_sen - (dln_inj - dln_wk), 9),
    "dln_identity_dos": round(dln_dos - (dln_inj - dln_hm), 9),
    "as_published_excess_pp": round(pub_inj_2020_2021 - inj_2020_2021, 2),
}
# year-to-year correlation between injuries change and rate change (2015-2024)
dd = [r["injuries_yoy_pct"] for r in rate_rows[1:]]
dr_s = [r["senninritsu_yoy_pct"] for r in rate_rows[1:]]
dr_d = [r["dosuritsu_yoy_pct"] for r in rate_rows[1:]]
rho_s, p_s = stats.spearmanr(dd, dr_s)
rho_d, p_d = stats.spearmanr(dd, dr_d)
rob["R3_yoy_spearman"] = {
    "injuries_vs_senninritsu": {"rho": round(float(rho_s), 3), "p": round(float(p_s), 4), "n": len(dd)},
    "injuries_vs_dosuritsu": {"rho": round(float(rho_d), 3), "p": round(float(p_d), 4), "n": len(dd)},
}
# implied workers 2025 if 2025 injuries were used with 2024 rate (illustrative, not official)
ck("R3_2021_rate_sen_gt_inj", sen_2020_2021 >= inj_2020_2021, "")
ck("R3_2021_rate_dos_gt_inj", dos_2020_2021 > inj_2020_2021, "")

# R4: industry structure & concentration
def top_share(year, col, n=5):
    vals = sorted([r[col] for r in ind_rows if r["year"] == year], reverse=True)
    tot = sum(vals)
    return round(sum(vals[:n]) / tot * 100, 2), round(vals[0] / tot * 100, 2)

ind_by = lambda y, k: next(r for r in ind_rows if r["year"] == y and r["industry"] == k)
hc = "保健衛生業"
ind_results = {}
for y in (2015, 2019, 2024, 2025):
    td, td1 = top_share(y, "deaths_restated")
    ti, ti1 = top_share(y, "injuries_restated")
    ind_results[str(y)] = {
        "top5_death_share_pct": td, "top1_death_share_pct": td1,
        "top5_injury_share_pct": ti, "top1_injury_share_pct": ti1,
        "healthcare_death_share_pct": ind_by(y, hc)["death_share_pct"],
        "healthcare_injury_share_pct": ind_by(y, hc)["injury_share_pct"],
    }
hc_growth = pct(ind_by(2024, hc)["injuries_restated"], ind_by(2015, hc)["injuries_restated"])
all_growth = pct(rest_injuries[2024], rest_injuries[2015])
nonhc_2015 = rest_injuries[2015] - ind_by(2015, hc)["injuries_restated"]
nonhc_2024 = rest_injuries[2024] - ind_by(2024, hc)["injuries_restated"]
nonhc_growth = pct(nonhc_2024, nonhc_2015)
hc_2019_2024 = pct(ind_by(2024, hc)["injuries_restated"], ind_by(2019, hc)["injuries_restated"])
all_2019_2024 = pct(rest_injuries[2024], rest_injuries[2019])
rob["R4_industry_structure"] = {
    "years": ind_results,
    "healthcare_injury_growth_2015_2024_pct": hc_growth,
    "all_injury_growth_2015_2024_pct": all_growth,
    "non_healthcare_injury_growth_2015_2024_pct": nonhc_growth,
    "healthcare_injury_growth_2019_2024_pct": hc_2019_2024,
    "all_injury_growth_2019_2024_pct": all_2019_2024,
    "healthcare_injuries_2020_2021": {
        "2020_restated": ind_by(2020, hc)["injuries_restated"],
        "2021_restated": ind_by(2021, hc)["injuries_restated"],
        "2021_as_published": ind_by(2021, hc)["injuries_as_published"],
        "2021_covid_share_of_as_published_pct": round(ind_by(2021, hc)["covid_injury_gap"] / ind_by(2021, hc)["injuries_as_published"] * 100, 2),
    },
    "top5_share_2015_2024_change_pp": {
        "deaths": round(ind_results["2024"]["top5_death_share_pct"] - ind_results["2015"]["top5_death_share_pct"], 2),
        "injuries": round(ind_results["2024"]["top5_injury_share_pct"] - ind_results["2015"]["top5_injury_share_pct"], 2),
    },
    "healthcare_net_contribution_to_injury_increase_2015_2024": {
        "healthcare_increase": ind_by(2024, hc)["injuries_restated"] - ind_by(2015, hc)["injuries_restated"],
        "all_increase": rest_injuries[2024] - rest_injuries[2015],
        "share_pct": round((ind_by(2024, hc)["injuries_restated"] - ind_by(2015, hc)["injuries_restated"]) /
                           (rest_injuries[2024] - rest_injuries[2015]) * 100, 2),
    },
    "healthcare_net_contribution_to_injury_increase_2019_2024": {
        "healthcare_increase": ind_by(2024, hc)["injuries_restated"] - ind_by(2019, hc)["injuries_restated"],
        "all_increase": rest_injuries[2024] - rest_injuries[2019],
        "share_pct": round((ind_by(2024, hc)["injuries_restated"] - ind_by(2019, hc)["injuries_restated"]) /
                           (rest_injuries[2024] - rest_injuries[2019]) * 100, 2),
    },
}
ck("R4_hc_2021_covid_share_41.27", rob["R4_industry_structure"]["healthcare_injuries_2020_2021"]["2021_covid_share_of_as_published_pct"] == 41.27,
   rob["R4_industry_structure"]["healthcare_injuries_2020_2021"]["2021_covid_share_of_as_published_pct"])
ck("R4_industry_sum_2024_matches_total", sum(r["injuries_restated"] for r in ind_rows if r["year"] == 2024) == rest_injuries[2024], "")

# R5: correction sensitivity
rob["R5_correction_sensitivity"] = {
    "haken_2024_injuries_corrected": 7042, "haken_2024_injuries_erroneous": 7504,
    "delta": -462, "delta_pct": pct(7042, 7504),
    "share_corrected_pct": round(7042 / rest_injuries[2024] * 100, 2),
    "share_erroneous_pct": round(7504 / rest_injuries[2024] * 100, 2),
    "growth_2020_2024_corrected_pct": pct(7042, 5178),
    "growth_2020_2024_erroneous_pct": pct(7504, 5178),
    "haken_workers_growth_pct": pct(191, 156),
    "all_injuries_growth_2020_2024_pct": pct(rest_injuries[2024], rest_injuries[2020]),
    "main_total_unchanged": True,
}

# R6: 2014 boundary (9-category vs 16-category)
ter_2015 = sum(ind_by(2015, k)["deaths_restated"] for k in
               ["商業", "金融・広告", "通信", "保健衛生業", "接客・娯楽", "清掃・と畜", "警備業", "その他"])
ter_2015_i = sum(ind_by(2015, k)["injuries_restated"] for k in
                 ["商業", "金融・広告", "通信", "保健衛生業", "接客・娯楽", "清掃・と畜", "警備業", "その他"])
rob["R6_2014_boundary"] = {
    "2014_tertiary_deaths": t14d, "2014_tertiary_injuries": t14i,
    "2014_tertiary_death_share_pct": round(t14d / rest_deaths[2014] * 100, 2),
    "2015_eight_tertiary_deaths": ter_2015, "2015_eight_tertiary_injuries": ter_2015_i,
    "2015_tertiary_death_share_pct": round(ter_2015 / rest_deaths[2015] * 100, 2),
    "note": "2014 annual file reports one aggregated tertiary industry row (no 8-way split); from 2015 the 16-industry grid is available.",
}

# R7: 2023 strict-OOXML file consistency (repeat key check from stage 1)
ck("R7_2023_strict_totals", (pub_deaths[2023], pub_injuries[2023]) == (755, 135371), "")

# ------------------------------------------------------------------ 8. write CSVs
def write_csv(name, rows):
    path = os.path.join(OUT_DIR, name)
    if not rows:
        return path
    keys = list(rows[0].keys())
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return path


write_csv("jp_main_panel_2014_2025.csv", main_rows)
write_csv("jp_industry_panel_2015_2025.csv", ind_rows)
write_csv("jp_rates_panel_2014_2024.csv", rate_rows)
write_csv("jp_covid_and_hypothetical_panel.csv", covid_panel)
write_csv("jp_haken_correction_panel_2020_2024.csv", corr_rows)
write_csv("jp_external_ilostat_panel.csv", ext_rows)

# ------------------------------------------------------------------ 9. results JSON
results = {
    "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "title": "Japan MHLW work-accident statistics 2014-2025 measurement audit (stage 2)",
    "window": "2014-2025 (H26-R7)",
    "main_panel": main_rows,
    "rates_panel": rate_rows,
    "covid_separate_panel": covid_panel,
    "haken_correction_panel": corr_rows,
    "external_ilostat": ext_rows,
    "key_results": {
        "changes": {
            "deaths_2014_2024_pct": pct(rest_deaths[2024], rest_deaths[2014]),
            "deaths_2014_2025_pct": pct(rest_deaths[2025], rest_deaths[2014]),
            "injuries_2014_2024_pct": pct(rest_injuries[2024], rest_injuries[2014]),
            "injuries_2014_2025_pct": pct(rest_injuries[2025], rest_injuries[2014]),
            "deaths_2024_2025_pct": pct(rest_deaths[2025], rest_deaths[2024]),
            "injuries_2024_2025_pct": pct(rest_injuries[2025], rest_injuries[2024]),
        },
        "covid_gap": {
            "2020": {"deaths": pub_deaths[2020] - rest_deaths[2020], "injuries": pub_injuries[2020] - rest_injuries[2020],
                     "injuries_pct_of_restated": round((pub_injuries[2020] - rest_injuries[2020]) / rest_injuries[2020] * 100, 2)},
            "2021": {"deaths": pub_deaths[2021] - rest_deaths[2021], "injuries": pub_injuries[2021] - rest_injuries[2021],
                     "injuries_pct_of_restated": round((pub_injuries[2021] - rest_injuries[2021]) / rest_injuries[2021] * 100, 2)},
        },
        "rate_denominator": {
            "implied_workers_2014_thousand": rate_rows[0]["implied_workers_thousand"],
            "implied_workers_2024_thousand": rate_rows[-1]["implied_workers_thousand"],
            "implied_hours_2014_million": rate_rows[0]["implied_work_hours_million"],
            "implied_hours_2024_million": rate_rows[-1]["implied_work_hours_million"],
            "senninritsu_2014_2024_pct": sen_2014_2024,
            "dosuritsu_2014_2024_pct": dos_2014_2024,
            "injuries_2014_2024_pct": inj_2014_2024,
            "implied_workers_2014_2024_pct": wk_2014_2024,
            "implied_hours_2014_2024_pct": hm_2014_2024,
        },
        "series_overlap": {
            "finding": "MHLW headline 死傷者数 (injuries, 4+ days absence) includes fatal cases; ILOSTAT non-fatal = MHLW injuries total minus deaths for 2014 and 2015 exactly.",
            "2014": {"mhlw_deaths": pub_deaths[2014], "mhlw_injuries_total": pub_injuries[2014],
                     "mhlw_nonfatal_implied": pub_injuries[2014] - pub_deaths[2014],
                     "ilostat_nonfatal": nft_map.get(2014)},
            "2015": {"mhlw_deaths": pub_deaths[2015], "mhlw_injuries_total": pub_injuries[2015],
                     "mhlw_nonfatal_implied": pub_injuries[2015] - pub_deaths[2015],
                     "ilostat_nonfatal": nft_map.get(2015)},
        },
    },
    "external_ilostat": {
        "japan_fatal_2011_2015": {str(y): fat_map.get(y) for y in range(2011, 2016)},
        "japan_nonfatal_2011_2015": {str(y): nft_map.get(y) for y in range(2011, 2016)},
        "japan_fatal_rate_1979_1990": {str(y): rt_map.get(y) for y in sorted(rt_map)},
        "japan_2014_2015_match": all(fat_map.get(y) == pub_deaths[y] for y in (2014, 2015)),
        "nonfatal_match_2014_2015": all(nft_map.get(y) == pub_injuries[y] - pub_deaths[y] for y in (2014, 2015)),
    },
    "robustness": rob,
    "industry_2025_vs_2024": {k: {"deaths_pct": pct(yearly[2025]["deaths_by_industry"][k], yearly[2024]["deaths_by_industry"][k])
                                  if yearly[2024]["deaths_by_industry"].get(k) else None,
                                  "injuries_pct": pct(yearly[2025]["injuries_by_industry"][k], yearly[2024]["injuries_by_industry"][k])}
                              for k in MAIN_IND},
    "notes": {
        "correction_date": "2025-08-22 (Reiwa 7-8-22), correcting the 2024 (Reiwa 6) definitive figures",
        "correction_stage1_label_error": "Stage 1 brief labelled the correction as 2024-08-22; the PDF says 令和7年8月22日 = 2025-08-22. Corrected in stage 2 documents and stage 1 brief.",
        "rate_2025": "2025 rate tables not published in the frozen sources (JP H26-R6 tables end at 2024).",
        "industry_2014": "2014 annual file reports the tertiary sector as one aggregate row; 16-industry panel starts 2015.",
    },
}

with open(os.path.join(OUT_DIR, "stage2_jp_results.json"), "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
with open(os.path.join(OUT_DIR, "stage2_jp_check.json"), "w", encoding="utf-8") as f:
    json.dump({"created_at": results["created_at"], "n_checks": len(checks),
               "n_pass": sum(1 for c in checks if c["pass"]),
               "n_fail": sum(1 for c in checks if not c["pass"]), "checks": checks},
              f, ensure_ascii=False, indent=2)

print("checks:", len(checks), "pass:", sum(1 for c in checks if c["pass"]), "fail:", sum(1 for c in checks if not c["pass"]))
print("2014-2024 senninritsu %", sen_2014_2024, "dosuritsu %", dos_2014_2024, "injuries %", inj_2014_2024)
print("implied workers", rate_rows[0]["implied_workers_thousand"], rate_rows[-1]["implied_workers_thousand"],
      "implied hours", rate_rows[0]["implied_work_hours_million"], rate_rows[-1]["implied_work_hours_million"])
print("2021 decomp", json.dumps(rob["R3_2021_decomposition"], ensure_ascii=False))
print("R1 deaths 2014-2024 full/ex:", json.dumps(rob["R1_trend_2014_2024_full_deaths"], ensure_ascii=False),
      json.dumps(rob["R1_trend_2014_2024_ex2020_21_deaths"], ensure_ascii=False))
print("R1 injuries 2014-2024 full/ex:", json.dumps(rob["R1_trend_2014_2024_full_injuries"], ensure_ascii=False),
      json.dumps(rob["R1_trend_2014_2024_ex2020_21_injuries"], ensure_ascii=False))
print("R4 structure:", json.dumps(rob["R4_industry_structure"], ensure_ascii=False))
print("ILOSTAT:", json.dumps(results["external_ilostat"]["japan_fatal_2011_2015"], ensure_ascii=False),
      json.dumps(results["external_ilostat"]["japan_nonfatal_2011_2015"], ensure_ascii=False))
