# -*- coding: utf-8 -*-
"""Generate the two 600-dpi manuscript figures for the round-028 Japan
work accident statistics measurement audit.

Inputs are the frozen Stage 2 panels and results JSON in
阶段2-B-日本劳动灾害统计测量审计. Outputs go to
阶段3-B-日本劳动灾害统计测量审计/figures/.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S2 = BASE / "阶段2-B-日本劳动灾害统计测量审计"
S3 = BASE / "阶段3-B-日本劳动灾害统计测量审计"
FIG = S3 / "figures"
FIG.mkdir(parents=True, exist_ok=True)

W = 4016.0 / 600.0

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 8.0,
        "axes.titlesize": 8.8,
        "axes.labelsize": 8.0,
        "xtick.labelsize": 7.2,
        "ytick.labelsize": 7.2,
        "legend.fontsize": 6.9,
        "axes.linewidth": 0.8,
        "savefig.dpi": 600,
        "figure.dpi": 600,
    }
)

C_DEATH = "#8C3B3B"
C_DEATHPUB = "#C97B7B"
C_INJ = "#1F4E79"
C_INJPUB = "#6FA3C8"
C_COVID = "#CC79A7"
C_RATE = "#0072B2"
C_DOS = "#D55E00"
C_WORKERS = "#009E73"
C_HOURS = "#E69F00"
C_INJLINE = "#1F4E79"
C_HC = "#0072B2"
C_HCSHARE = "#D55E00"
C_ERR = "#C0392B"
C_GRAY = "#777777"


def read_csv(name: str) -> list[dict[str, str]]:
    with open(S2 / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save(fig: plt.Figure, stem: str) -> tuple[Path, Path]:
    png = FIG / f"{stem}.png"
    tif = FIG / f"{stem}.tif"
    tmp = FIG / f"_tmp_{stem}.png"
    fig.savefig(tmp, dpi=600, facecolor="white")
    im = Image.open(tmp).convert("RGB")
    im.save(png, dpi=(600, 600))
    im.save(tif, compression="tiff_lzw", dpi=(600, 600))
    tmp.unlink()
    return png, tif


def panel_label(ax: plt.Axes, letter: str, title: str) -> None:
    ax.set_title(f"{letter}  {title}", loc="left", fontweight="bold", pad=5)


def fmt_thousand(v: float) -> str:
    return f"{v:,.0f}"


main = read_csv("jp_main_panel_2014_2025.csv")
rates = read_csv("jp_rates_panel_2014_2024.csv")
covid = read_csv("jp_covid_and_hypothetical_panel.csv")
haken = read_csv("jp_haken_correction_panel_2020_2024.csv")
ext = read_csv("jp_external_ilostat_panel.csv")
ind = read_csv("jp_industry_panel_2015_2025.csv")
res = json.loads((S2 / "stage2_jp_results.json").read_text(encoding="utf-8"))

P = {int(r["year"]): r for r in main}
R = {int(r["year"]): r for r in rates}
C = {int(r["year"]): r for r in covid}
H = {int(r["year"]): r for r in haken}
E = {int(r["year"]): r for r in ext}
YEARS = list(range(2014, 2026))
RYEARS = list(range(2014, 2025))
CYEARS = list(range(2022, 2026))
HYEARS = list(range(2020, 2025))
IYEARS = list(range(2015, 2026))
assert sorted(P) == YEARS and sorted(R) == RYEARS and sorted(C) == CYEARS
assert sorted(H) == HYEARS and sorted(IYEARS) == IYEARS

# industry aggregates rebuilt from the 176-row panel
IND: dict[int, dict[str, tuple[int, int]]] = {}
for r in ind:
    y = int(r["year"])
    IND.setdefault(y, {})[r["industry"]] = (int(r["deaths_restated"]), int(r["injuries_restated"]))
assert sorted(IND) == IYEARS
hc_inj = {y: IND[y]["保健衛生業"][1] for y in IYEARS}
hc_deaths = {y: IND[y]["保健衛生業"][0] for y in IYEARS}
tot_inj = {y: sum(v[1] for v in IND[y].values()) for y in IYEARS}
tot_deaths = {y: sum(v[0] for v in IND[y].values()) for y in IYEARS}
hc_share = {y: hc_inj[y] / tot_inj[y] * 100 for y in IYEARS}
top5_share = {y: sum(sorted((v[1] for v in IND[y].values()), reverse=True)[:5]) / tot_inj[y] * 100 for y in IYEARS}

# assertions double-checking the frozen sources
assert (int(P[2014]["deaths_as_published"]), int(P[2024]["deaths_as_published"]), int(P[2025]["deaths_as_published"])) == (1057, 746, 700)
assert (int(P[2014]["injuries_as_published"]), int(P[2024]["injuries_as_published"]), int(P[2025]["injuries_as_published"])) == (119535, 135718, 135333)
assert (int(P[2020]["covid_injury_gap"]), int(P[2021]["covid_injury_gap"])) == (6041, 19332)
assert (int(C[2022]["covid_separate_injuries"]), int(C[2025]["covid_separate_injuries"])) == (155989, 4987)
assert (int(H[2024]["haken_injuries"]), int(H[2020]["haken_injuries"])) == (7042, 5178)
assert (hc_inj[2015], hc_inj[2024], hc_inj[2025]) == (10708, 18867, 19291)
assert abs(hc_share[2015] - 9.21) < 0.005 and abs(hc_share[2024] - 13.90) < 0.005 and abs(hc_share[2025] - 14.25) < 0.005
assert (float(R[2014]["rate_senninritsu_per_1000"]), float(R[2024]["rate_senninritsu_per_1000"])) == (2.2773, 2.3481)
assert (float(R[2014]["rate_dosuritsu_per_million_hours"]), float(R[2024]["rate_dosuritsu_per_million_hours"])) == (1.117, 1.2371)
assert res["key_results"]["rate_denominator"]["senninritsu_2014_2024_pct"] == 3.11
assert res["key_results"]["rate_denominator"]["dosuritsu_2014_2024_pct"] == 10.75
assert res["robustness"]["R4_industry_structure"]["healthcare_injury_growth_2015_2024_pct"] == 76.2

# ================================================================== Figure 1
fig, axes = plt.subplots(4, 1, figsize=(W, 10.6))
fig.subplots_adjust(left=0.105, right=0.925, top=0.955, bottom=0.050, hspace=0.60)

# ---------------- Panel A: deaths and injuries, kept vs as published
ax = axes[0]
ax.axvspan(2019.55, 2021.45, color="#F3ECEF", zorder=0)
ax2 = ax.twinx()
deaths_res = [int(P[y]["deaths_excluding_covid"]) for y in YEARS]
deaths_pub = [int(P[y]["deaths_as_published"]) for y in YEARS]
inj_res = [int(P[y]["injuries_excluding_covid"]) for y in YEARS]
inj_pub = [int(P[y]["injuries_as_published"]) for y in YEARS]

ax.plot(YEARS, deaths_res, color=C_DEATH, lw=1.25, marker="o", ms=2.4, mfc="white", mew=0.6, zorder=4,
        label="Deaths (restated; excludes COVID-19)")
ax.plot([2019, 2020, 2021, 2022], [deaths_pub[5], deaths_pub[6], deaths_pub[7], deaths_pub[8]],
        color=C_DEATHPUB, lw=0.95, ls=(0, (3, 1.6)), marker="D", ms=2.3, mfc="white", mew=0.6, zorder=3,
        label="Deaths as published in 2020-2021 files")
ax2.plot(YEARS, inj_res, color=C_INJ, lw=1.25, marker="s", ms=2.2, mfc="white", mew=0.6, zorder=4,
         label="Injuries (restated; excludes COVID-19)")
ax2.plot([2019, 2020, 2021, 2022], [inj_pub[5], inj_pub[6], inj_pub[7], inj_pub[8]],
         color=C_INJPUB, lw=0.95, ls=(0, (3, 1.6)), marker="D", ms=2.3, mfc="white", mew=0.6, zorder=3,
         label="Injuries as published in 2020-2021 files")

ax.annotate("1,057", xy=(2014, 1057), xytext=(2013.68, 1004), fontsize=6.3, ha="left", va="center",
            color="#222222", arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
ax.annotate("700", xy=(2025, 700), xytext=(2025.22, 668), fontsize=6.3, ha="left", va="center",
            color="#222222", arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
ax2.annotate("119,535", xy=(2014, 119535), xytext=(2014.25, 122800), fontsize=6.3, ha="left", va="center",
             color="#222222", arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
ax2.annotate("135,333", xy=(2025, 135333), xytext=(2024.35, 143200), fontsize=6.3, ha="left", va="center",
             color="#222222", arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
ax.text(2014.10, 1128, "2020-2021 files: published values include COVID-19 work accidents (shaded)",
        fontsize=6.0, ha="left", va="top", color="#4A2C3A")
ax.text(2014.10, 1092, "gaps removed by the 2022 restatement: 2020 +18 deaths, +6,041 injuries (4.83%); 2021 +89 deaths, +19,332 injuries (14.80%)",
        fontsize=5.8, ha="left", va="top", color="#4A2C3A")

ax.set_xlim(2013.6, 2026.1)
ax.set_ylim(620, 1135)
ax2.set_ylim(112000, 158000)
ax.set_ylabel("Deaths")
ax2.set_ylabel("Injuries (4+ days,\ndeaths included)")
ax.set_xticks(YEARS)
ax.set_xticklabels([str(y) for y in YEARS])
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top"]].set_visible(False)
ax2.spines[["top"]].set_visible(False)
panel_label(ax, "A", "Deaths and injuries with 4 or more days of absence, 2014-2025")
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper center", ncol=2, frameon=False, handlelength=1.7, columnspacing=1.0,
          bbox_to_anchor=(0.5, -0.155))

# ---------------- Panel B: separate COVID-19 tables 2022-2025 (stacked)
ax = axes[1]
head = [int(C[y]["main_injuries_excluding_covid"]) for y in CYEARS]
sepc = [int(C[y]["covid_separate_injuries"]) for y in CYEARS]
hyp = [int(C[y]["hypothetical_including_covid"]) for y in CYEARS]
pct = [float(C[y]["covid_pct_of_main"]) for y in CYEARS]
hpct = [float(C[y]["hyp_pct_of_main"]) for y in CYEARS]
ax.bar(CYEARS, head, width=0.56, color=C_INJ, edgecolor="white", zorder=3, label="Headline injuries (excluding COVID-19)")
ax.bar(CYEARS, sepc, width=0.56, bottom=head, color=C_COVID, edgecolor="white", zorder=3,
       label="Separate COVID-19 injury table")
for y, h, s, t, p, q in zip(CYEARS, head, sepc, hyp, pct, hpct):
    ax.text(y, t + 4000, f"{t:,} ({q:.2f}%)", ha="center", va="bottom", fontsize=6.1, color="#222222")
    ax.text(y, t + 27000, f"COVID table {s:,} ({p:.2f}%)", ha="center", va="bottom", fontsize=5.8, color="#7A3B6A")
    ax.text(y, h / 2, f"{h:,}", ha="center", va="center", fontsize=5.8, color="white")
ax.set_xlim(2021.45, 2025.55)
ax.set_ylim(0, 430000)
ax.set_xticks(CYEARS)
ax.set_xticklabels([str(y) for y in CYEARS])
ax.set_ylabel("Injuries")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: fmt_thousand(v)))
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top", "right"]].set_visible(False)
panel_label(ax, "B", "Separate COVID-19 injury tables and hypothetical combined totals, 2022-2025")
ax.legend(loc="upper right", frameon=False, handlelength=1.4, bbox_to_anchor=(1.0, 1.0))

# ---------------- Panel C: 22 August 2025 correction and dispatched workers
ax = axes[2]
hw = [int(H[y]["haken_workers_10k"]) for y in HYEARS]
hsh = [float(H[y]["haken_injury_share_pct"]) for y in HYEARS]
hdead = [int(H[y]["haken_deaths"]) for y in HYEARS]
ax.bar(HYEARS, [int(H[y]["haken_injuries"]) for y in HYEARS], width=0.58, color="#3D6E9E", edgecolor="white", zorder=3,
       label="Dispatched-worker injuries (corrected series)")
ax.bar([2024.46], [7504], width=0.26, color="none", edgecolor=C_ERR, hatch="////", lw=0.9, zorder=3,
       label="Erroneous 2024 value (7,504)")
ax2 = ax.twinx()
ax2.plot(HYEARS, hsh, color=C_DOS, lw=1.2, marker="o", ms=2.4, mfc="white", mew=0.6, zorder=4,
         label="Share of all injuries (%)")
ax2.plot([2024], [5.53], color=C_ERR, marker="o", ms=2.6, mfc="white", mew=0.7, ls="none", zorder=5)
ax.text(2023.78, 7220, "7,042", fontsize=6.0, ha="center", va="bottom", color="#222222")
ax.text(2024.50, 7650, "7,504 erroneous", fontsize=5.8, ha="left", va="bottom", color=C_ERR)
ax2.text(2024.50, 5.60, "5.53", fontsize=5.8, ha="left", va="center", color=C_ERR)
ax.text(2019.55, 8560, "2020-2024: +36.00% corrected vs +44.92% erroneous",
        fontsize=5.8, ha="left", va="top", color="#222222")
ax.text(2019.55, 8270, "all-worker injuries +8.47%; dispatched workers +22.44%",
        fontsize=5.8, ha="left", va="top", color="#222222")
ax.set_xlim(2019.5, 2025.45)
ax.set_ylim(4300, 8600)
ax2.set_ylim(3.4, 6.0)
ax.set_xticks(HYEARS)
ax.set_xticklabels([str(y) for y in HYEARS])
ax.set_ylabel("Dispatched-worker injuries")
ax2.set_ylabel("Share of all injuries (%)")
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top"]].set_visible(False)
ax2.spines[["top"]].set_visible(False)
panel_label(ax, "C", "22 August 2025 correction and dispatched-worker series, 2020-2024")
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper center", ncol=2, frameon=False, handlelength=1.5, columnspacing=0.8,
          bbox_to_anchor=(0.5, -0.155))

# ---------------- Panel D: overlap of the two headline series and ILOSTAT control
ax = axes[3]
ex = [r for r in ext if r["year"] in ("2014", "2015")]
xs = [0, 1]
headline = [119535, 116311]
nonfatal = [int(r["ilostat_nonfatal_cases"]) for r in ex]
deaths = [1057, 972]
bw = 0.34
ax.bar([i - bw / 2 for i in xs], headline, width=bw, color=C_INJ, edgecolor="white", zorder=3,
       label="Headline injuries (includes deaths)")
ax.bar([i + bw / 2 for i in xs], nonfatal, width=bw, color=C_WORKERS, edgecolor="white", zorder=3,
       label="ILOSTAT non-fatal cases (injuries minus deaths)")
for i, (a, b, d) in enumerate(zip(headline, nonfatal, deaths)):
    ax.text(i - bw / 2, a + 1800, f"{a:,}", ha="center", va="bottom", fontsize=6.1, color="#222222")
    ax.text(i + bw / 2, b + 1800, f"{b:,}", ha="center", va="bottom", fontsize=6.1, color="#222222")
    ax.text(i, max(a, b) + 13500, f"difference = deaths: {d:,}", ha="center", va="bottom", fontsize=6.0, color=C_DEATH)
ax.text(0.01, 0.985, "ILOSTAT fatal = MHLW deaths,\n2011-2015: all 5 years equal",
        transform=ax.transAxes, ha="left", va="top", fontsize=6.0, color="#333333", linespacing=1.3)
ax.set_xticks(xs)
ax.set_xticklabels(["2014", "2015"])
ax.set_xlim(-0.6, 1.6)
ax.set_ylim(0, 185000)
ax.set_ylabel("Cases")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: fmt_thousand(v)))
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top", "right"]].set_visible(False)
panel_label(ax, "D", "Overlap of the two headline series against ILOSTAT Japan, 2014-2015")
ax.legend(loc="upper right", frameon=False, handlelength=1.5, bbox_to_anchor=(1.0, 1.0))

f1_stem = "Figure1_Japan_series_covid_correction"
save(fig, f1_stem)
plt.close(fig)

src1 = FIG / "Figure1_source.csv"
with open(src1, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["panel", "year_or_period", "series", "value", "unit", "flag"])
    for y in YEARS:
        flag_pub = "as_published_includes_covid" if y in (2020, 2021) else "same_as_restated"
        w.writerow(["A", y, "deaths_restated", f'{int(P[y]["deaths_excluding_covid"])}', "count", ""])
        w.writerow(["A", y, "deaths_published", f'{int(P[y]["deaths_as_published"])}', "count", flag_pub])
        w.writerow(["A", y, "injuries_restated", f'{int(P[y]["injuries_excluding_covid"])}', "count", ""])
        w.writerow(["A", y, "injuries_published", f'{int(P[y]["injuries_as_published"])}', "count", flag_pub])
    for y in CYEARS:
        w.writerow(["B", y, "headline_injuries", f'{int(C[y]["main_injuries_excluding_covid"])}', "count", ""])
        w.writerow(["B", y, "covid_separate_injuries", f'{int(C[y]["covid_separate_injuries"])}', "count", ""])
        w.writerow(["B", y, "hypothetical_total", f'{int(C[y]["hypothetical_including_covid"])}', "count", "illustration"])
        w.writerow(["B", y, "covid_pct_of_headline", f'{float(C[y]["covid_pct_of_main"])}', "percent", ""])
        w.writerow(["B", y, "hypothetical_pct_of_headline", f'{float(C[y]["hyp_pct_of_main"])}', "percent", "illustration"])
    for y in HYEARS:
        w.writerow(["C", y, "haken_injuries", f'{int(H[y]["haken_injuries"])}', "count", "corrected"])
        w.writerow(["C", y, "haken_deaths", f'{int(H[y]["haken_deaths"])}', "count", "corrected"])
        w.writerow(["C", y, "haken_workers_10k", f'{int(H[y]["haken_workers_10k"])}', "ten_thousand", ""])
        w.writerow(["C", y, "haken_injury_share_pct", f'{float(H[y]["haken_injury_share_pct"])}', "percent", "corrected"])
    w.writerow(["C", 2024, "haken_injuries_erroneous", "7504", "count", "erroneous"])
    w.writerow(["C", 2024, "haken_injury_share_pct_erroneous", "5.53", "percent", "erroneous"])
    for y in (2014, 2015):
        w.writerow(["D", y, "headline_injuries", f'{int(P[y]["injuries_as_published"])}', "count", ""])
        w.writerow(["D", y, "ilostat_nonfatal", f'{int(E[y]["ilostat_nonfatal_cases"])}', "count", ""])
        w.writerow(["D", y, "deaths", f'{int(P[y]["deaths_as_published"])}', "count", ""])
    for y in range(2011, 2016):
        w.writerow(["D", y, "mhlw_deaths", f'{int(E[y]["mhlw_deaths"])}', "count", ""])
        w.writerow(["D", y, "ilostat_fatal", f'{int(E[y]["ilostat_fatal_cases"])}', "count", ""])

# ================================================================== Figure 2
fig, axes = plt.subplots(4, 1, figsize=(W, 10.6))
fig.subplots_adjust(left=0.105, right=0.925, top=0.955, bottom=0.050, hspace=0.60)

# ---------------- Panel A: published rates 2014-2024
ax = axes[0]
sen = [float(R[y]["rate_senninritsu_per_1000"]) for y in RYEARS]
dos = [float(R[y]["rate_dosuritsu_per_million_hours"]) for y in RYEARS]
ax2 = ax.twinx()
ax.plot(RYEARS, sen, color=C_RATE, lw=1.25, marker="o", ms=2.4, mfc="white", mew=0.6, zorder=4,
        label="Senninritsu (injuries per 1,000 workers)")
ax2.plot(RYEARS, dos, color=C_DOS, lw=1.25, marker="s", ms=2.2, mfc="white", mew=0.6, zorder=4,
         label="Dosuritsu (injuries per million hours)")
ax.text(2014.05, 2.440, "Senninritsu +3.11% (2.2773 to 2.3481)", fontsize=6.4, ha="left", va="top", color=C_RATE)
ax.text(2014.05, 2.405, "Dosuritsu +10.75% (1.1170 to 1.2371)", fontsize=6.4, ha="left", va="top", color=C_DOS)
ax.annotate("2.3481", xy=(2024, 2.3481), xytext=(2022.05, 2.395), fontsize=6.2, ha="left", va="center",
            color=C_RATE, arrowprops=dict(arrowstyle="-", lw=0.5, color=C_RATE))
ax2.annotate("1.2371", xy=(2024, 1.2371), xytext=(2022.05, 1.308), fontsize=6.2, ha="left", va="center",
             color=C_DOS, arrowprops=dict(arrowstyle="-", lw=0.5, color=C_DOS))
ax.set_xlim(2013.6, 2025.0)
ax.set_ylim(2.14, 2.46)
ax2.set_ylim(1.04, 1.34)
ax.set_ylabel("Senninritsu per 1,000 workers", color=C_RATE)
ax2.set_ylabel("Dosuritsu per million hours", color=C_DOS)
ax.tick_params(axis="y", colors=C_RATE)
ax2.tick_params(axis="y", colors=C_DOS)
ax.set_xticks(RYEARS)
ax.set_xticklabels([str(y) for y in RYEARS])
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top"]].set_visible(False)
ax2.spines[["top"]].set_visible(False)
panel_label(ax, "A", "Published incidence rates, 2014-2024 (no 2025 rate table was published)")

# ---------------- Panel B: implied denominators indexed to 2014=100
ax = axes[1]
ax.axvspan(2019.55, 2021.45, color="#EAF1F8", zorder=0)
dw = [float(R[y]["implied_workers_thousand"]) for y in RYEARS]
dh = [float(R[y]["implied_work_hours_million"]) for y in RYEARS]
di = [int(R[y]["injuries_excluding_covid"]) for y in RYEARS]
iw = [v / dw[0] * 100 for v in dw]
ih = [v / dh[0] * 100 for v in dh]
ii = [v / di[0] * 100 for v in di]
ax.plot(RYEARS, ii, color=C_INJLINE, lw=1.25, marker="s", ms=2.2, mfc="white", mew=0.6, zorder=4,
        label="Injuries excluding COVID-19 (+13.54%)")
ax.plot(RYEARS, iw, color=C_WORKERS, lw=1.25, marker="o", ms=2.4, mfc="white", mew=0.6, zorder=4,
        label="Implied workers (+10.11%)")
ax.plot(RYEARS, ih, color=C_HOURS, lw=1.25, marker="^", ms=2.4, mfc="white", mew=0.6, zorder=4,
        label="Implied hours (+2.52%)")
ax.axhline(100, color="#888888", lw=0.7, ls=(0, (3, 2)), zorder=1)
ax.annotate("113.54", xy=(2024, ii[-1]), xytext=(2024.25, 115.6), fontsize=6.0, ha="left", va="center",
            color="#222222", arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
ax.annotate("110.11", xy=(2024, iw[-1]), xytext=(2024.2, 108.6), fontsize=6.0, ha="left", va="center",
            color="#222222", arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
ax.annotate("102.52", xy=(2024, ih[-1]), xytext=(2024.2, 100.0), fontsize=6.0, ha="left", va="center",
            color="#222222", arrowprops=dict(arrowstyle="-", lw=0.5, color="#666666"))
ax.text(2020.5, 117.7, "2020-2021", fontsize=5.7, ha="center", va="top", color="#333333")
ax.text(2019.30, 98.6, "2020 hours -3.33%; 2021 hours -0.28%", fontsize=5.8, ha="left", va="center", color="#333333")
ax.set_xlim(2013.6, 2025.6)
ax.set_ylim(96, 118)
ax.set_ylabel("Index, 2014 = 100")
ax.set_xticks(RYEARS)
ax.set_xticklabels([str(y) for y in RYEARS])
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top", "right"]].set_visible(False)
panel_label(ax, "B", "Restated injuries and implied denominators, index 2014 = 100, 2014-2024")
ax.legend(loc="upper left", frameon=False, handlelength=1.7, bbox_to_anchor=(0.01, 0.99))

# ---------------- Panel C: year-on-year changes and rate decomposition
ax = axes[2]
yy = list(range(2015, 2025))
ch_inj = [float(R[y]["injuries_yoy_pct"]) for y in yy]
ch_sen = [float(R[y]["senninritsu_yoy_pct"]) for y in yy]
ch_dos = [float(R[y]["dosuritsu_yoy_pct"]) for y in yy]
ax.bar(yy, ch_inj, width=0.56, color="#B7C9DB", edgecolor="white", zorder=3, label="Injuries (numerator)")
ax.plot(yy, ch_sen, color=C_RATE, lw=1.2, marker="o", ms=2.3, mfc="white", mew=0.6, zorder=4,
        label="Senninritsu change (%)")
ax.plot(yy, ch_dos, color=C_DOS, lw=1.2, marker="s", ms=2.2, mfc="white", mew=0.6, zorder=4,
        label="Dosuritsu change (%)")
ax.axhline(0, color="#333333", lw=0.8, zorder=2)
ax.text(2014.55, 8.05, "2021: injuries +4.37%, senninritsu +4.37%, dosuritsu +4.66%; implied hours -0.28% adds 0.29 pp",
        fontsize=5.8, ha="left", va="top", color="#222222")
ax.text(2014.55, 6.75, "2020: injuries -0.39%, senninritsu +0.31%, dosuritsu +3.03%; implied hours -3.33%",
        fontsize=5.8, ha="left", va="top", color="#222222")
ax.set_xlim(2014.45, 2024.6)
ax.set_ylim(-5.6, 8.4)
ax.set_ylabel("Year-on-year change (%)")
ax.set_xticks(yy)
ax.set_xticklabels([str(y) for y in yy])
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top", "right"]].set_visible(False)
panel_label(ax, "C", "Year-on-year changes in injuries and in the two rates, 2015-2024")
ax.legend(loc="lower left", ncol=3, frameon=False, handlelength=1.6, columnspacing=0.9, bbox_to_anchor=(0.0, 0.015))

# ---------------- Panel D: healthcare injuries and share 2015-2025
ax = axes[3]
hc = [hc_inj[y] for y in IYEARS]
sh = [hc_share[y] for y in IYEARS]
cols = [C_HC if y < 2025 else "#C96A3B" for y in IYEARS]
ax.bar(IYEARS, hc, width=0.60, color=cols, edgecolor="white", zorder=3,
       label="Healthcare and sanitation injuries (restated)")
ax2 = ax.twinx()
ax2.plot(IYEARS, sh, color=C_HCSHARE, lw=1.2, marker="o", ms=2.4, mfc="white", mew=0.6, zorder=4,
         label="Healthcare share of all injuries (%)")
for y, v in zip(IYEARS, hc):
    ax.text(y, v - 400, f"{v:,}", ha="center", va="top", fontsize=5.3, color="white", rotation=90)
ax.text(2014.58, 35100, "Healthcare injuries: 10,708 (2015) to 18,867 (2024; +76.20%) and 19,291 (2025)\n2015-2024: all industries +16.69%; all other industries +10.65%; share 9.21% to 13.90% then 14.25% (2025)\nHealthcare share of the net injury increase: 42.04% (2015-2024); 52.52% (2019-2024); top-5 injury share 71.98%-72.31%",
        fontsize=5.6, ha="left", va="top", color="#222222", linespacing=1.3)
ax.set_xlim(2014.45, 2025.55)
ax.set_ylim(0, 36500)
ax2.set_ylim(0, 20.0)
ax.set_ylabel("Healthcare injuries")
ax2.set_ylabel("Share of all injuries (%)")
ax.set_xticks(IYEARS)
ax.set_xticklabels([str(y) for y in IYEARS])
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top"]].set_visible(False)
ax2.spines[["top"]].set_visible(False)
panel_label(ax, "D", "Healthcare and sanitation injuries and their share of all injuries, 2015-2025")
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper left", ncol=2, frameon=False, handlelength=1.6, columnspacing=0.9,
          bbox_to_anchor=(0.0, 0.82))

f2_stem = "Figure2_Japan_rates_denominators_industry"
save(fig, f2_stem)
plt.close(fig)

src2 = FIG / "Figure2_source.csv"
with open(src2, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["panel", "year_or_period", "series", "value", "unit", "flag"])
    for y in RYEARS:
        w.writerow(["A", y, "senninritsu_per_1000", f'{float(R[y]["rate_senninritsu_per_1000"])}', "per_1000_workers", ""])
        w.writerow(["A", y, "dosuritsu_per_million_hours", f'{float(R[y]["rate_dosuritsu_per_million_hours"])}', "per_million_hours", ""])
    for y in RYEARS:
        w.writerow(["B", y, "injuries_excluding_covid", f'{int(R[y]["injuries_excluding_covid"])}', "count", ""])
        w.writerow(["B", y, "implied_workers_thousand", f'{float(R[y]["implied_workers_thousand"])}', "thousand", ""])
        w.writerow(["B", y, "implied_work_hours_million", f'{float(R[y]["implied_work_hours_million"])}', "million_hours", ""])
    for y in yy:
        w.writerow(["C", y, "injuries_yoy_pct", f'{float(R[y]["injuries_yoy_pct"])}', "percent", ""])
        w.writerow(["C", y, "senninritsu_yoy_pct", f'{float(R[y]["senninritsu_yoy_pct"])}', "percent", ""])
        w.writerow(["C", y, "dosuritsu_yoy_pct", f'{float(R[y]["dosuritsu_yoy_pct"])}', "percent", ""])
    for y in IYEARS:
        w.writerow(["D", y, "healthcare_injuries", f'{hc_inj[y]}', "count", ""])
        w.writerow(["D", y, "healthcare_share_pct", f'{hc_share[y]:.2f}', "percent", ""])
        w.writerow(["D", y, "all_injuries_restated", f'{tot_inj[y]}', "count", ""])
        w.writerow(["D", y, "top5_injury_share_pct", f'{top5_share[y]:.2f}', "percent", ""])

print("figures written:")
for p in sorted(FIG.glob("Figure*")):
    print(" ", p.name, p.stat().st_size)
