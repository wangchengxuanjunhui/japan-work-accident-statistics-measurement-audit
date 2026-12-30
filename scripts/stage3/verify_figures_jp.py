# -*- coding: utf-8 -*-
"""Independent verification of the round-028 Japan stage 3 figures."""
from __future__ import annotations

import csv
import datetime
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S2 = BASE / "阶段2-B-日本劳动灾害统计测量审计"
S3 = BASE / "阶段3-B-日本劳动灾害统计测量审计"
FIG = S3 / "figures"

checks: list[dict] = []


def chk(cid: str, desc: str, ok: bool, detail: object = "") -> None:
    checks.append({"id": cid, "desc": desc, "ok": bool(ok), "detail": str(detail)})


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read_rows(p: Path) -> list[dict[str, str]]:
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


manifest = json.loads((FIG / "figure_sources.json").read_text(encoding="utf-8"))
res = json.loads((S2 / "stage2_jp_results.json").read_text(encoding="utf-8"))
main = read_rows(S2 / "jp_main_panel_2014_2025.csv")
rates = read_rows(S2 / "jp_rates_panel_2014_2024.csv")
covid = read_rows(S2 / "jp_covid_and_hypothetical_panel.csv")
haken = read_rows(S2 / "jp_haken_correction_panel_2020_2024.csv")
ext = read_rows(S2 / "jp_external_ilostat_panel.csv")
ind = read_rows(S2 / "jp_industry_panel_2015_2025.csv")
P = {int(r["year"]): r for r in main}
R = {int(r["year"]): r for r in rates}
C = {int(r["year"]): r for r in covid}
H = {int(r["year"]): r for r in haken}
E = {int(r["year"]): r for r in ext}
IND: dict[int, dict[str, tuple[int, int]]] = {}
for r in ind:
    IND.setdefault(int(r["year"]), {})[r["industry"]] = (int(r["deaths_restated"]), int(r["injuries_restated"]))
IYEARS = list(range(2015, 2026))
hc_inj = {y: IND[y]["保健衛生業"][1] for y in IYEARS}
tot_inj = {y: sum(v[1] for v in IND[y].values()) for y in IYEARS}
hc_share = {y: hc_inj[y] / tot_inj[y] * 100 for y in IYEARS}
top5 = {y: sum(sorted((v[1] for v in IND[y].values()), reverse=True)[:5]) / tot_inj[y] * 100 for y in IYEARS}

expected = {
    "Figure1": ("Figure1_Japan_series_covid_correction", 4016, 6360, "Figure1_source.csv", 106),
    "Figure2": ("Figure2_Japan_rates_denominators_industry", 4016, 6360, "Figure2_source.csv", 129),
}

for label, (stem, width, height, src_name, nrows) in expected.items():
    entry = manifest["figures"][label]
    png = FIG / f"{stem}.png"
    tif = FIG / f"{stem}.tif"
    chk(f"{label}_exists", f"{label} PNG and TIFF exist", png.exists() and tif.exists())
    chk(f"{label}_manifest_png", f"{label} manifest PNG hash and bytes", entry["png"]["sha256"] == sha(png) and entry["png"]["bytes"] == png.stat().st_size)
    chk(f"{label}_manifest_tif", f"{label} manifest TIFF hash and bytes", entry["tif"]["sha256"] == sha(tif) and entry["tif"]["bytes"] == tif.stat().st_size)
    im_png = Image.open(png)
    im_tif = Image.open(tif)
    chk(f"{label}_dims", f"{label} dimensions {width}x{height}", im_png.size == (width, height) and im_tif.size == (width, height), (im_png.size, im_tif.size))
    chk(f"{label}_mode", f"{label} mode RGB", im_png.mode == "RGB" and im_tif.mode == "RGB", (im_png.mode, im_tif.mode))
    dpi_png = tuple(round(float(x), 3) for x in im_png.info.get("dpi", (0, 0)))
    dpi_tif = tuple(round(float(x), 3) for x in im_tif.info.get("dpi", (0, 0)))
    chk(f"{label}_dpi", f"{label} 600 dpi", all(abs(x - 600) < 0.01 for x in dpi_png + dpi_tif), (dpi_png, dpi_tif))
    comp = im_tif.tag_v2.get(259)
    chk(f"{label}_lzw", f"{label} TIFF LZW compression", comp == 5, comp)
    diff = ImageChops.difference(im_png.convert("RGB"), im_tif.convert("RGB"))
    chk(f"{label}_pixels_equal", f"{label} PNG and TIFF pixels identical", diff.getbbox() is None)
    src = FIG / src_name
    data = read_rows(src)
    chk(f"{label}_source_exists", f"{label} source CSV exists", src.exists())
    chk(f"{label}_source_rows", f"{label} source CSV rows {nrows}", len(data) == nrows, len(data))
    chk(f"{label}_source_hash", f"{label} source CSV hash", entry["source_csv_sha256"] == sha(src) and entry["source_csv_bytes"] == src.stat().st_size)

# Source panel hashes against Stage 2 frozen files
for name, info in manifest["source_panels"].items():
    chk("PANEL_" + name, f"source file hash {name}", info["sha256"] == sha(S2 / name) and info["bytes"] == (S2 / name).stat().st_size)

# Figure 1 source values
d1 = read_rows(FIG / "Figure1_source.csv")
v1 = {(r["panel"], r["year_or_period"], r["series"]): r["value"] for r in d1}
for key, val in [
    (("A", "2014", "deaths_restated"), "1057"),
    (("A", "2024", "deaths_restated"), "746"),
    (("A", "2025", "deaths_restated"), "700"),
    (("A", "2014", "injuries_restated"), "119535"),
    (("A", "2024", "injuries_restated"), "135718"),
    (("A", "2025", "injuries_restated"), "135333"),
    (("A", "2020", "deaths_published"), "802"),
    (("A", "2021", "deaths_published"), "867"),
    (("A", "2020", "injuries_published"), "131156"),
    (("A", "2021", "injuries_published"), "149918"),
    (("B", "2022", "covid_separate_injuries"), "155989"),
    (("B", "2022", "covid_pct_of_headline"), "117.86"),
    (("B", "2022", "hypothetical_total"), "288344"),
    (("B", "2022", "hypothetical_pct_of_headline"), "217.86"),
    (("B", "2023", "covid_pct_of_headline"), "24.85"),
    (("B", "2024", "covid_pct_of_headline"), "11.2"),
    (("B", "2025", "covid_separate_injuries"), "4987"),
    (("B", "2025", "covid_pct_of_headline"), "3.68"),
    (("B", "2025", "hypothetical_total"), "140320"),
    (("B", "2025", "hypothetical_pct_of_headline"), "103.68"),
    (("C", "2020", "haken_injuries"), "5178"),
    (("C", "2020", "haken_workers_10k"), "156"),
    (("C", "2020", "haken_injury_share_pct"), "4.14"),
    (("C", "2024", "haken_injuries"), "7042"),
    (("C", "2024", "haken_workers_10k"), "191"),
    (("C", "2024", "haken_injury_share_pct"), "5.19"),
    (("C", "2024", "haken_injuries_erroneous"), "7504"),
    (("C", "2024", "haken_injury_share_pct_erroneous"), "5.53"),
    (("D", "2014", "headline_injuries"), "119535"),
    (("D", "2014", "ilostat_nonfatal"), "118478"),
    (("D", "2014", "deaths"), "1057"),
    (("D", "2015", "headline_injuries"), "116311"),
    (("D", "2015", "ilostat_nonfatal"), "115339"),
    (("D", "2015", "deaths"), "972"),
    (("D", "2011", "mhlw_deaths"), "1024"),
    (("D", "2011", "ilostat_fatal"), "1024"),
    (("D", "2013", "mhlw_deaths"), "1030"),
]:
    chk(f"F1_{key}", f"Figure 1 value {key}", v1.get(key) == val, v1.get(key))
chk("F1_row_split", "Figure 1 has 106 rows = 48 A + 20 B + 22 C + 16 D",
    sum(1 for r in d1 if r["panel"] == "A") == 48 and sum(1 for r in d1 if r["panel"] == "B") == 20
    and sum(1 for r in d1 if r["panel"] == "C") == 22 and sum(1 for r in d1 if r["panel"] == "D") == 16)
chk("F1_pub_flags", "Figure 1 flags 2020 and 2021 as published including COVID-19",
    all(r["flag"] == "as_published_includes_covid" for r in d1
        if r["panel"] == "A" and r["year_or_period"] in ("2020", "2021") and r["series"].endswith("_published"))
    and all(r["flag"] == "same_as_restated" for r in d1
            if r["panel"] == "A" and r["year_or_period"] not in ("2020", "2021") and r["series"].endswith("_published")))

# Figure 2 source values
d2 = read_rows(FIG / "Figure2_source.csv")
v2 = {(r["panel"], r["year_or_period"], r["series"]): r["value"] for r in d2}
for key, val in [
    (("A", "2014", "senninritsu_per_1000"), "2.2773"),
    (("A", "2024", "senninritsu_per_1000"), "2.3481"),
    (("A", "2014", "dosuritsu_per_million_hours"), "1.117"),
    (("A", "2024", "dosuritsu_per_million_hours"), "1.2371"),
    (("B", "2014", "injuries_excluding_covid"), "119535"),
    (("B", "2014", "implied_workers_thousand"), "52489.8"),
    (("B", "2014", "implied_work_hours_million"), "107014.3"),
    (("B", "2024", "injuries_excluding_covid"), "135718"),
    (("B", "2024", "implied_workers_thousand"), "57799.1"),
    (("B", "2024", "implied_work_hours_million"), "109706.6"),
    (("B", "2020", "implied_work_hours_million"), "108016.1"),
    (("C", "2021", "injuries_yoy_pct"), "4.37"),
    (("C", "2021", "senninritsu_yoy_pct"), "4.37"),
    (("C", "2021", "dosuritsu_yoy_pct"), "4.66"),
    (("C", "2020", "injuries_yoy_pct"), "-0.39"),
    (("C", "2020", "senninritsu_yoy_pct"), "0.31"),
    (("C", "2020", "dosuritsu_yoy_pct"), "3.03"),
    (("D", "2015", "healthcare_injuries"), "10708"),
    (("D", "2015", "healthcare_share_pct"), "9.21"),
    (("D", "2015", "all_injuries_restated"), "116311"),
    (("D", "2015", "top5_injury_share_pct"), "71.98"),
    (("D", "2024", "healthcare_injuries"), "18867"),
    (("D", "2024", "healthcare_share_pct"), "13.90"),
    (("D", "2024", "all_injuries_restated"), "135718"),
    (("D", "2024", "top5_injury_share_pct"), "72.00"),
    (("D", "2025", "healthcare_injuries"), "19291"),
    (("D", "2025", "healthcare_share_pct"), "14.25"),
    (("D", "2025", "all_injuries_restated"), "135333"),
    (("D", "2025", "top5_injury_share_pct"), "72.31"),
]:
    chk(f"F2_{key}", f"Figure 2 value {key}", v2.get(key) == val, v2.get(key))
chk("F2_row_split", "Figure 2 has 129 rows = 22 A + 33 B + 30 C + 44 D",
    sum(1 for r in d2 if r["panel"] == "A") == 22 and sum(1 for r in d2 if r["panel"] == "B") == 33
    and sum(1 for r in d2 if r["panel"] == "C") == 30 and sum(1 for r in d2 if r["panel"] == "D") == 44)

# Cross-check figure sources against frozen panels
for y in range(2014, 2026):
    chk(f"CROSS_A1_{y}", f"Figure 1A deaths {y} matches main panel",
        v1[("A", str(y), "deaths_restated")] == P[y]["deaths_excluding_covid"]
        and v1[("A", str(y), "injuries_restated")] == P[y]["injuries_excluding_covid"])
    chk(f"CROSS_A2_{y}", f"Figure 1A published {y} matches main panel",
        v1[("A", str(y), "deaths_published")] == P[y]["deaths_as_published"]
        and v1[("A", str(y), "injuries_published")] == P[y]["injuries_as_published"])
for y in range(2014, 2025):
    chk(f"CROSS_2A_{y}", f"Figure 2A rates {y} match rates panel",
        v2[("A", str(y), "senninritsu_per_1000")] == R[y]["rate_senninritsu_per_1000"]
        and v2[("A", str(y), "dosuritsu_per_million_hours")] == f'{float(R[y]["rate_dosuritsu_per_million_hours"])}')
    chk(f"CROSS_2B_{y}", f"Figure 2B denominator {y} matches rates panel",
        v2[("B", str(y), "implied_workers_thousand")] == R[y]["implied_workers_thousand"]
        and v2[("B", str(y), "implied_work_hours_million")] == R[y]["implied_work_hours_million"])
for y in range(2015, 2026):
    chk(f"CROSS_2D_{y}", f"Figure 2D healthcare {y} matches industry panel",
        v2[("D", str(y), "healthcare_injuries")] == str(hc_inj[y])
        and v2[("D", str(y), "healthcare_share_pct")] == f"{hc_share[y]:.2f}"
        and v2[("D", str(y), "top5_injury_share_pct")] == f"{top5[y]:.2f}")

# Identities
chk("ID_nonfatal_2014", "119535 - 1057 = 118478", 119535 - 1057 == 118478)
chk("ID_nonfatal_2015", "116311 - 972 = 115339", 116311 - 972 == 115339)
chk("ID_haken_growth", "7042/5178 - 1 = +36.00%", abs((7042 / 5178 - 1) * 100 - 36.00) < 0.005)
chk("ID_haken_err_growth", "7504/5178 - 1 = +44.92%", abs((7504 / 5178 - 1) * 100 - 44.92) < 0.005)
chk("ID_share_corr", "7042/135718 = 5.19%", abs(7042 / 135718 * 100 - 5.19) < 0.005)
chk("ID_share_err", "7504/135718 = 5.53%", abs(7504 / 135718 * 100 - 5.53) < 0.005)
chk("ID_hc_growth", "18867/10708 - 1 = +76.20%", abs((18867 / 10708 - 1) * 100 - 76.20) < 0.005)
chk("ID_hc_contrib", "(18867-10708)/(135718-116311) = 42.04%", abs((18867 - 10708) / (135718 - 116311) * 100 - 42.04) < 0.005)
chk("ID_workers_idx", "57799.1/52489.8 = 110.11", abs((57799.1 / 52489.8 - 1) * 100 - 10.11) < 0.005)
chk("ID_hours_idx", "109706.6/107014.3 = 102.52", abs((109706.6 / 107014.3 - 1) * 100 - 2.52) < 0.005)
chk("ID_inj_idx", "135718/119535 = 113.54", abs((135718 / 119535 - 1) * 100 - 13.54) < 0.005)
chk("ID_sen_pct", "2.3481/2.2773 - 1 = +3.11%", abs((2.3481 / 2.2773 - 1) * 100 - 3.11) < 0.005)
chk("ID_dos_pct", "1.2371/1.1170 - 1 = +10.75%", abs((1.2371 / 1.1170 - 1) * 100 - 10.75) < 0.005)
chk("ID_res_agrees", "key results agree with stage-2 results JSON",
    res["key_results"]["changes"]["deaths_2014_2025_pct"] == -33.77
    and res["key_results"]["rate_denominator"]["implied_workers_2014_2024_pct"] == 10.11
    and res["robustness"]["R4_industry_structure"]["healthcare_net_contribution_to_injury_increase_2015_2024"]["share_pct"] == 42.04)

# Captions and manifest
text = (FIG / "figure_captions.md").read_text(encoding="utf-8")
chk("CAP_two", "two figure captions present", all(f"**Figure {i}." in text for i in (1, 2)) and "**Figure 3." not in text)
for token in ["1,057", "746", "700", "119,535", "135,718", "135,333", "18 deaths", "6,041", "4.83%", "89 deaths", "19,332", "14.80%",
              "155,989", "33,637", "15,196", "4,987", "117.86%", "24.85%", "11.20%", "3.68%", "288,344", "169,008", "150,914", "140,320",
              "217.86%", "124.85%", "111.20%", "103.68%", "5,178", "7,042", "+36.00%", "+8.47%", "+22.44%", "7,504", "+44.92%",
              "5.19%", "5.53%", "4.14%", "118,478", "115,339", "1,024", "1,093", "1,030",
              "2.2773", "2.3481", "+3.11%", "1.1170", "1.2371", "+10.75%", "52,489.8", "57,799.1", "+10.11%", "107,014.3", "109,706.6", "+2.52%",
              "+13.54%", "-3.33%", "-0.28%", "4.37%", "4.66%", "0.29", "0.31%", "3.03%", "-0.39%",
              "10,708", "18,867", "19,291", "+76.20%", "9.21%", "13.90%", "14.25%", "16.69%", "10.65%", "42.04%", "52.52%", "71.98%", "72.31%"]:
    chk("CAP_" + token, f"caption token {token}", token in text)
chk("CAP_script", "manifest script hash", manifest["generated_script_sha256"] == sha(HERE / "make_figures_jp.py"))
chk("CAP_caption_hash", "manifest caption hash", manifest["captions_sha256"] == sha(FIG / "figure_captions.md"))
chk("CAP_no_placeholder", "caption has no TODO or TBD", "TODO" not in text and "TBD" not in text and "to be" not in text.lower())

npass = sum(1 for c in checks if c["ok"])
nfail = len(checks) - npass
out = {
    "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "checks_total": len(checks),
    "passed": npass,
    "failed": nfail,
    "all_pass": nfail == 0,
    "checks": checks,
}
(FIG / "verify_figures_jp_result.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
print(f"checks={len(checks)} passed={npass} failed={nfail} all_pass={nfail == 0}")
for c in checks:
    if not c["ok"]:
        print("FAIL", c["id"], c["desc"], c["detail"])
