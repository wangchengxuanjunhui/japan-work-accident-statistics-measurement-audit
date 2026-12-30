# -*- coding: utf-8 -*-
"""Generate Supplementary_Tables_S1_S6_Japan.md directly from the stage-2 panels
and frozen-source manifests. No value is typed by hand."""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S1 = BASE / "阶段1-B-日本劳动灾害统计测量审计"
S2 = BASE / "阶段2-B-日本劳动灾害统计测量审计"
S3 = BASE / "阶段3-B-日本劳动灾害统计测量审计"

IND_EN = {
    "製造業": "Manufacturing",
    "鉱業": "Mining",
    "建設業": "Construction",
    "交通運輸事業": "Transport",
    "陸上貨物運送事業": "Land cargo transport",
    "港湾運送業": "Port transport",
    "林業": "Forestry",
    "農業・畜産・水産業": "Agriculture, livestock and fisheries",
    "商業": "Commerce",
    "金融・広告": "Finance and advertising",
    "通信": "Communication",
    "保健衛生業": "Healthcare and sanitation",
    "接客・娯楽": "Hospitality and entertainment",
    "清掃・と畜": "Cleaning and slaughtering",
    "警備業": "Security",
    "その他": "Other",
}


def read_csv(name: str) -> list[dict]:
    with open(S2 / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def md_table(headers: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


def main() -> None:
    parts: list[str] = []
    parts.append("# Supplementary Tables S1-S6: Japanese work accident statistics measurement audit, 2014-2025\n")
    parts.append("> Generated from the stage-2 panels and frozen source manifests. All values are published aggregate official statistics. Dates: 30 December 2026.\n")

    # S1 main panel
    main_rows = read_csv("jp_main_panel_2014_2025.csv")
    headers = ["Year", "Era", "Deaths published", "Injuries published", "Deaths excl. COVID-19",
               "Injuries excl. COVID-19", "COVID-19 death gap", "COVID-19 injury gap",
               "Gap % of restated injuries", "Deaths yoy %", "Injuries yoy %", "Deaths index 2014=100",
               "Injuries index 2014=100", "Senninritsu per 1,000", "Dosuritsu per million hours", "COVID-19 scope flag"]
    rows = []
    for r in main_rows:
        rows.append([r["year"], r["era"], r["deaths_as_published"], r["injuries_as_published"],
                     r["deaths_excluding_covid"], r["injuries_excluding_covid"], r["covid_death_gap"],
                     r["covid_injury_gap"], r["covid_injury_pct_of_restated"],
                     r["deaths_yoy_pct_restated"] or "", r["injuries_yoy_pct_restated"] or "",
                     r["deaths_index_2014"], r["injuries_index_2014"],
                     r["rate_senninritsu_per_1000"] or "", r["rate_dosuritsu_per_million_hours"] or "",
                     r["covid_scope_flag"]])
    parts.append("## Supplementary Table S1. Main panel, Japan, 2014-2025\n")
    parts.append(md_table(headers, rows) + "\n")
    parts.append("Note: Injuries cover deaths and injuries with 4 or more days of absence and include deaths. COVID-19 scope flags: outside_covid_scope (2014-2019), as_published_includes_covid (2020-2021 annual files), excludes_covid_note (2022-2025 annual files). Rates for 2025 were not published in the frozen files.\n")

    # S2 industry panel
    ind = read_csv("jp_industry_panel_2015_2025.csv")
    years = [str(y) for y in range(2015, 2026)]
    for metric, label in [("deaths_restated", "S2a"), ("injuries_restated", "S2b")]:
        rows = []
        for ind_name in IND_EN:
            vals = {r["year"]: r[metric] for r in ind if r["industry"] == ind_name}
            rows.append([f"{IND_EN[ind_name]} ({ind_name})"] + [vals[y] for y in years])
        parts.append(f"## Supplementary Table {label}. 16-industry panel, {label} ({'deaths' if metric == 'deaths_restated' else 'injuries'}), 2015-2025\n")
        parts.append(md_table(["Industry"] + years, rows) + "\n")
        parts.append("Note: Values for 2015-2024 are the restated (excluding COVID-19) values from supplementary tables 1 and 2 of the 2024 definitive figures. Values for 2025 are from the 2025 annual workbook. Industry sums equal the annual totals in every year.\n")

    # S3 rates panel
    rr = read_csv("jp_rates_panel_2014_2024.csv")
    headers = ["Year", "Senninritsu", "Dosuritsu", "Injuries excl. COVID-19", "Implied workers (000)",
               "Implied hours (million)", "Senninritsu yoy %", "Dosuritsu yoy %", "Injuries yoy %",
               "Implied workers yoy %", "Implied hours yoy %"]
    rows = [[r["year"], r["rate_senninritsu_per_1000"], r["rate_dosuritsu_per_million_hours"],
             r["injuries_excluding_covid"], r["implied_workers_thousand"], r["implied_work_hours_million"],
             r["senninritsu_yoy_pct"] or "", r["dosuritsu_yoy_pct"] or "", r["injuries_yoy_pct"] or "",
             r["implied_workers_yoy_pct"] or "", r["implied_hours_yoy_pct"] or ""] for r in rr]
    parts.append("## Supplementary Table S3. Published rates and implied denominators, 2014-2024\n")
    parts.append(md_table(headers, rows) + "\n")
    parts.append("Note: Implied workers equal injuries divided by senninritsu, implied hours equal injuries divided by dosuritsu. They are reconstructed from four-decimal published rates for denominator auditing and are not official denominator values.\n")

    # S4 covid + haken
    cv = read_csv("jp_covid_and_hypothetical_panel.csv")
    headers = ["Year", "Headline injuries excl. COVID-19", "Separate COVID-19 table", "Hypothetical incl. COVID-19",
               "COVID-19 table % of headline", "Hypothetical total % of headline"]
    rows = [[r["year"], r["main_injuries_excluding_covid"], r["covid_separate_injuries"],
             r["hypothetical_including_covid"], r["covid_pct_of_main"], r["hyp_pct_of_main"]] for r in cv]
    parts.append("## Supplementary Table S4a. Separate COVID-19 injury tables and hypothetical old-definition totals, 2022-2025\n")
    parts.append(md_table(headers, rows) + "\n")
    parts.append("Note: The 2022 separate COVID-19 table value is taken from the comparison column of the 2023 workbook. Hypothetical totals add the separate table to headline injuries as an illustration only.\n")

    hk = read_csv("jp_haken_correction_panel_2020_2024.csv")
    headers = ["Year", "Dispatched-worker injuries", "Dispatched-worker deaths", "Dispatched workers (10,000)",
               "All-worker injuries excl. COVID-19", "Share of all injuries %", "Deaths as % of all deaths",
               "Injuries per 1,000 dispatched workers"]
    rows = [[r["year"], r["haken_injuries"], r["haken_deaths"], r["haken_workers_10k"],
             r["all_injuries_excluding_covid"], r["haken_injury_share_pct"], r["haken_death_share_pct"],
             r["haken_injuries_per_worker"]] for r in hk]
    parts.append("## Supplementary Table S4b. Dispatched-worker series after the 22 August 2025 correction, 2020-2024\n")
    parts.append(md_table(headers, rows) + "\n")
    parts.append("Note: Values are the corrected series from supplementary table 8 of the 2024 definitive figures. Dispatched workers are counted at 1 June each year. Erroneous 2024 values were 7,504 injuries and 13 deaths.\n")

    # S5 ILOSTAT
    ext = read_csv("jp_external_ilostat_panel.csv")
    headers = ["Year", "MHLW deaths", "ILOSTAT fatal cases", "Fatal match", "MHLW injury total",
               "ILOSTAT non-fatal cases", "MHLW non-fatal implied", "Non-fatal match", "ILOSTAT note"]
    rows = [[r["year"], r["mhlw_deaths"], r["ilostat_fatal_cases"], r["fatal_match"],
             r["mhlw_injuries_total_from_source"] or "", r["ilostat_nonfatal_cases"],
             r["mhlw_nonfatal_implied"] or "", r["nonfatal_match"] or "", r["ilostat_note"]] for r in ext]
    parts.append("## Supplementary Table S5. External ILOSTAT comparison, 2011-2015\n")
    parts.append(md_table(headers, rows) + "\n")
    parts.append("Note: ILOSTAT Japan fatal cases are from the ILO Survey on Industrial Accidents and cover deaths occurring within the same reference financial year (2011-2013) or within 1 year (2014-2015). Non-fatal cases for 2014 and 2015 equal the MHLW injury total minus deaths.\n")

    # S6 source manifest
    m1 = json.loads((S1 / "stage1_jp_source_manifest.json").read_text(encoding="utf-8"))["files"]
    m2 = json.loads((S2 / "stage2_jp_source_manifest.json").read_text(encoding="utf-8"))["files"]
    headers = ["No", "Category", "Frozen file", "Bytes", "SHA-256", "URL"]
    rows = []
    n = 0
    for k, v in m1.items():
        n += 1
        cat = "Official MHLW"
        if k.endswith(".xls") or ("kakutei" in k) or ("-16.xlsx" in k):
            cat = "Official MHLW annual definitive workbook" if k in ("jp_14_kakutei.xls", "jp_15_kakutei.xls", "jp_16_kakutei.xls", "jp_17-kakutei.xls", "jp_18-kakutei.xls", "jp_19-16.xlsx", "jp_20-kakutei.xlsx", "jp_21-16.xlsx", "jp_22-16.xlsx", "jp_23-16.xlsx", "jp_24-16.xlsx", "jp_25-16.xlsx") else "Official MHLW anzeninfo table"
        rows.append([n, cat, k, v["bytes"], v["sha256"], v["url"]])
    for k, v in m2.items():
        n += 1
        rows.append([n, "External ILOSTAT", k, v["bytes"], v["sha256"], v["url"]])
    parts.append("## Supplementary Table S6. Frozen source manifest (25 files)\n")
    parts.append(md_table(headers, rows) + "\n")
    parts.append("Note: 22 official MHLW files (12 annual definitive workbooks, 4 anzeninfo tables, 3 PDF documents, 1 supplementary table PDF, 1 definitions PDF and 2 index pages) and 3 ILOSTAT Japan datasets frozen on 30 December 2026.\n")

    text = "\n".join(parts)
    out = S3 / "Supplementary_Tables_S1_S6_Japan.md"
    out.write_text(text, encoding="utf-8", newline="\n")
    print("wrote", out, out.stat().st_size, len(text.splitlines()), hashlib.sha256(out.read_bytes()).hexdigest())
    print("files S6", n)


if __name__ == "__main__":
    main()
