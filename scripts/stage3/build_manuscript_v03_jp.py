# -*- coding: utf-8 -*-
"""Build Manuscript_draft_v0.3 from v0.2: apply Gate B v1 adjudicated revisions
(references trimmed to 3 AJIM self-citations and renumbered, COVID-19 separate-table
provenance and wording, rounding sensitivity, overlap qualification, prevention and
international relevance, AMA DOI format, table/legend clarity). Reads v0.2, writes v0.3
only; assert every replacement hit exactly once. Prints key metrics."""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-日本劳动灾害统计测量审计"
V02 = S3 / "Manuscript_draft_v0.2.md"
V03 = S3 / "Manuscript_draft_v0.3.md"
text = V02.read_text(encoding="utf-8")

EDITS = [
    # Abstract
    ("ILOSTAT non-fatal cases equalled headline injuries minus deaths.",
     "In 2014-2015, ILOSTAT non-fatal cases equalled headline injuries minus deaths."),
    ("Healthcare injuries grew 76.20% and contributed 42.04% of the net increase.",
     "Healthcare injuries grew 76.20%, accounting for 42.04% of the net increase."),
    ("Measurement audit of aggregate official statistics using 22 frozen official files (annual workbooks, rate tables, correction notice, definitions) and three ILOSTAT series.",
     "Measurement audit of aggregate official statistics using 22 frozen files (annual workbooks, rate tables, correction notice, definitions) and three ILOSTAT series."),
    # Introduction
    ("The latest annual workbooks cover 2014-2025 (Heisei 26 to Reiwa 7) and underpin national monitoring and international reporting.",
     "The latest annual workbooks cover 2014-2025 (Heisei 26 to Reiwa 7) and underpin national monitoring and international reporting. The series corresponds to the ILOSTAT non-fatal and fatal case counts for Japan in the overlapping years, so a definitional break in it also affects cross-national comparisons."),
    ("The meaning of such a series depends on how cases are counted: reporting thresholds, coverage, classification changes and revisions shape numerator and denominator. Research on occupational injury surveillance has shown how severity thresholds and classification transitions create structural breaks [6], how surveillance pyramids and under-reporting shape recorded counts [7], how several official and insurance sources are combined for burden estimates [8], and how compensation claim series can track exposure over time [9]. Rate estimates depend on denominator definitions and reporting thresholds [10], and fatal counts depend on death-certificate or report ascertainment [11]. National trend analyses from Thailand's workers' compensation records for 2007-2024 [12], South Korean construction workers for 2009-2018 [13] and cross-system comparisons of workers' compensation in Singapore and Japan [14] describe counts and trends but do not audit definitional changes in the underlying national series. Japanese studies have examined severity by occupation and age [15] and individual risk factors for occupational accidents [16], and severity trends in Ontario illustrate how injury severity composition shifts over time [17].",
     "The meaning of such a series depends on how cases are counted: reporting thresholds, coverage, classification changes and revisions shape numerator and denominator. Research on occupational injury surveillance has shown how severity thresholds and classification transitions create structural breaks [6], how surveillance pyramids and under-reporting shape recorded counts [7], and how exposure definitions and reporting thresholds bias rate estimates [10]. National trend analyses from Thailand's workers' compensation records for 2007-2024 [12] and cross-system comparisons of workers' compensation in Singapore and Japan [14] describe counts and trends but do not audit definitional changes in the underlying national series. Japanese studies have examined severity by occupation and age [15] and individual risk factors for occupational accidents [16]."),
    ("The public tables describe definitions in footnotes [2], but no study has quantified what each feature does to the series or whether the two headline series overlap.",
     "The public tables describe definitions in footnotes [2], but the literature we found does not quantify what each feature does to the series or whether the two headline series overlap."),
    # Methods
    ("We conducted a cross-source measurement audit of publicly available aggregate official statistics.",
     "We conducted a cross-source measurement audit, defined here as a systematic cell-level reconciliation of published tables across editions, definitions and external sources, of publicly available aggregate official statistics."),
    ("Each file was recorded with its byte size and SHA-256 hash (Supplementary Table S6).",
     "Each file was recorded with its byte size and SHA-256 hash (Supplementary Table S6). Supplementary Tables S1 to S5 list the annual, industry, rate, COVID-19 and dispatched-worker panels."),
    ("No rate table for 2025 was published in the frozen files.",
     "No rate table for 2025 was published in the frozen files. The two rate tables are the 2024-edition anzeninfo series, whose notes state that from 2020 to 2024 injuries exclude COVID-19 [4][5]; earlier editions of the rate tables were not frozen, so previously published 2020-2021 rates are not compared. The separate COVID-19 injury tables in the 2023-2025 files are headed injured and dead due to COVID-19 infection (新型コロナウイルス感染症へのり患による死傷者); the frozen files do not state their reporting threshold or scope, so whether they are equivalent to the COVID-19 cases included in the 2020-2021 published values is not documented."),
    ("A1 recomputed year-on-year percentage changes and fitted descriptive log-linear trends (ordinary least squares on log counts with calendar years), reporting p values as descriptive only.",
     "A1 recomputed year-on-year percentage changes and fitted descriptive log-linear trends (ordinary least squares on log counts with calendar years) on the restated (COVID-19-excluded) values for 2020-2021, reporting p values as descriptive only."),
    ("checked industry sums against annual totals, and compared overlapping years cell by cell with the annual workbooks.",
     "checked industry sums against annual totals, and compared overlapping years cell by cell with the annual workbooks. The 2023 workbook uses the strict OOXML format and could not be read by the usual spreadsheet library; it was read with a dedicated parser and its 16-industry values matched the 2023 column of the supplementary tables exactly."),
    ("A4 quantified the COVID-19 break as published minus restated values for 2020 and 2021, summed the 16-industry gaps to establish whether the restatement equals sector-by-sector removal, and compared the separate COVID-19 injury tables in the 2022-2025 files with headline injuries to construct hypothetical old-definition totals.",
     "A4 quantified the COVID-19 break as published minus restated values for 2020 and 2021, summed the 16-industry gaps to establish whether the restatement is compatible with sector-by-sector removal, and compared the separate COVID-19 injury tables in the 2023-2025 files (the 2022 value is taken from the 2023 comparison column) with headline injuries to construct hypothetical combined totals for illustration only."),
    ("A6 reconstructed implied denominators as injuries divided by the published rate and decomposed year-on-year rate changes into the injury component and the denominator component (logarithmic decomposition).",
     "A6 reconstructed implied denominators as injuries divided by the published rate and decomposed year-on-year rate changes into the injury component and the denominator component (logarithmic decomposition). Because rates are printed to four decimals, A6 also repeated the reconstruction with each printed rate perturbed by plus or minus 0.00005 as a rounding sensitivity."),
    ("It ran 178 checks with no failure.",
     "All checks in the second script passed without failure (Supplementary Data)."),
    # Results
    ("### The 2014-2025 series and the 2025 downturn",
     "### The 2014-2025 series and the reported 2025 decline"),
    ("From 2014 to 2024, annual deaths fell from 1,057 to 746 (-29.42%)",
     "All changes and trends below use the restated (COVID-19-excluded) values for 2020 and 2021. From 2014 to 2024, annual deaths fell from 1,057 to 746 (-29.42%)"),
    ("so the restatement consists of sector-by-sector removal of COVID-19 cases without other sectoral changes.",
     "This is consistent with sector-by-sector removal of COVID-19 cases, although offsetting changes within sectors cannot be excluded."),
    ("From 2022 onward the annual files attach separate COVID-19 injury tables: 155,989 in 2022, 33,637 in 2023, 15,196 in 2024 and 4,987 in 2025, equal to 117.86%, 24.85%, 11.20% and 3.68% of headline injuries (Table 2, Panel B; Figure 1B). Adding them back as an old-definition illustration would give 288,344 injuries in 2022 (217.86% of the headline total), 169,008 in 2023 (124.85%), 150,914 in 2024 (111.20%) and 140,320 in 2025 (103.68%). The 2022 COVID-19 table alone exceeds the headline injury total, so published values before and after the change cannot be spliced without a definitional note.",
     "From the 2023 file onward the annual files attach separate COVID-19 injury tables (the 2022 value is taken from the 2023 comparison column): 155,989 in 2022, 33,637 in 2023, 15,196 in 2024 and 4,987 in 2025, equal to 117.86%, 24.85%, 11.20% and 3.68% of headline injuries (Table 2, Panel B; Figure 1B). Because the counting scope changed, published values before and after the change are not comparable without the restated values. The 2022 separate table is about eight times the 2021 COVID-19 gap (155,989 against 19,332), and the frozen files do not state the threshold or scope of these separate tables, so the difference may reflect a different case definition. Adding them to headline injuries as an arithmetic illustration gives hypothetical combined totals of 288,344 in 2022 (217.86% of the headline total), 169,008 in 2023 (124.85%), 150,914 in 2024 (111.20%) and 140,320 in 2025 (103.68%). The 2022 separate table exceeding the headline total shows the break is large, and a scope note alone does not restore comparability."),
    ("ILOSTAT fatal cases equal MHLW deaths in every year 2011-2015 (1,024, 1,093, 1,030, 1,057 and 972; Figure 1D). Adding the two headline series therefore double counts deaths, by 1,057 in 2014 and 700 in 2025. The ILOSTAT fatal rate series covers 1979-1990 only and was not compared directly.",
     "ILOSTAT fatal cases equal MHLW deaths in every year 2011-2015 (1,024, 1,093, 1,030, 1,057 and 972; Figure 1D). The exact non-fatal equality is verified for the two years 2014-2015; with the worksheet title, we read the published injury series as including deaths in all years. No ILOSTAT Japan observations after 2015 were available in the frozen series. Adding the two headline series therefore double counts deaths, by 1,057 in 2014 and 700 in 2025. The ILOSTAT fatal rate series covers 1979-1990 only and was not compared directly."),
    ("The correction notice of 22 August 2025 (Reiwa 7) revised nine entries in the 2024 definitive figures [18]. The substantive changes were in supplementary table 8 (dispatched workers) and in two figures in the main text: dispatched-worker injuries in 2024 fell from 7,504 to 7,042 (-462, -6.16%) and dispatched-worker deaths rose from 13 to 14, while machinery pinch injuries in the text changed from 4,690 to 4,692 and their year-on-year change from 218 to 216.",
     "The correction notice of 22 August 2025 (Reiwa 7) lists nine corrected items in the 2024 definitive figures [18]: the press release body (two pages), supplementary table 8 and seven reference-material items (industry comparisons and series, older-worker rate charts, age-adjusted rate charts and foreign-worker figures). The substantive numeric changes in the analysed tables were the four shown in Table 3 Panel A: in supplementary table 8 (dispatched workers), dispatched-worker injuries in 2024 fell from 7,504 to 7,042 (-462, -6.16%) and dispatched-worker deaths rose from 13 to 14, while machinery pinch injuries in the main text changed from 4,690 to 4,692 and their year-on-year change from 218 to 216."),
    ("The dosuritsu rose 4.66% against an injury change of +4.37% because implied hours fell from 108,016.1 to 107,717.6 million (-0.28%), adding 0.29 percentage points. Using the 2021 published",
     "The dosuritsu rose 4.66% against an injury change of +4.37% because implied hours fell from 108,016.1 to 107,717.6 million (-0.28%). The denominator adds 0.29 percentage points as the simple difference between 4.66% and 4.37%, and 0.28 percentage points in the logarithmic decomposition; perturbing each printed rate by plus or minus 0.00005 moves the simple difference to 0.28-0.30 percentage points and the logarithmic term to 0.27-0.28 percentage points. Under the same perturbation the 2020 dosuritsu change stays within 3.03-3.04%, the 2020 implied-hours change within -3.33% to -3.32%, and the 2021 implied-worker change within -0.005% to +0.004%. Using the 2021 published"),
    ("The 2023 workbook uses the strict OOXML format and could not be read by the usual spreadsheet library, and its 16-industry values matched the 2023 column of the supplementary tables exactly once read with a dedicated parser.",
     ""),
    # Discussion
    ("Second, the published injury series includes fatal cases, so deaths and injuries cannot be added and ILOSTAT non-fatal cases equal injuries minus deaths.",
     "Second, the published injury series includes fatal cases, so deaths and injuries cannot be added and ILOSTAT non-fatal cases equal injuries minus deaths in 2014-2015, the years verified."),
    ("Our findings extend the surveillance literature in several ways. Sears et al documented how a severity threshold and the ICD coding transition create structural breaks in occupational injury indicators [6]; the 2020-2021 COVID-19 break and the 2025 correction are the same type of break in a national annual series, with the difference that the size of the break can be quantified exactly from published tables. Huang and Friedman described the occupational injury surveillance pyramid and under-reporting [7]; our audit shows that the MHLW injury series sits above a 4-day reporting threshold, includes deaths, and is complemented by a separate death-report system, so the two series cover overlapping parts of the pyramid. Oliveri et al found that the death-certificate injury-at-work box had a sensitivity that fell over time [11]; the MHLW fatal counts come from death accident reports rather than death certificates and are small in several industries (18 healthcare deaths in 2025), so single-year changes of a few cases should be read cautiously. Adhikari et al combined surveillance, insurance and government statistics for burden estimates [8]; we reconciled annual workbooks, supplementary tables, rate tables, a correction notice and ILOSTAT in the same multi-source spirit. Sears et al showed how exposure definitions and reporting thresholds bias rate estimates [10], and we found the same denominator dependence in official rates, with implied hours changing the dosuritsu by 0.29 percentage points in 2021 and by 3.03% in 2020. Biswas et al reported changing severity of work-related injury in Ontario [17]; in Japan the industry concentration of injuries was stable and the main structural change was the rise of healthcare and sanitation injuries. Odes et al used compensation claims to track healthcare workers' exposure over time [9]; our finding that healthcare injuries rose 76.20% in 2015-2024 and contributed 42.04% of the net increase highlights why measurement of that sector matters for surveillance.",
     "Our findings extend the surveillance literature in several ways. Sears et al documented how a severity threshold and the ICD coding transition create structural breaks in occupational injury indicators [6]; the 2020-2021 COVID-19 break and the 2025 correction are the same type of break in a national annual series, with the difference that the size of the break can be quantified exactly from published tables. Huang and Friedman described the occupational injury surveillance pyramid and under-reporting [7]; our audit shows that the MHLW injury series sits above a 4-day reporting threshold, includes deaths, and is complemented by a separate death-report system, so the two series cover overlapping parts of the pyramid. Sears et al showed how exposure definitions and reporting thresholds bias rate estimates [10], and we found the same denominator dependence in official rates, with implied hours changing the dosuritsu by 0.29 percentage points in 2021 (0.28 in the logarithmic decomposition) and by 3.03% in 2020. In Japan the industry concentration of injuries was stable and the main structural change was the rise of healthcare and sanitation injuries, which accounted for 42.04% of the net increase in 2015-2024."),
    ("National trend studies from Thailand [12] and South Korea [13] described injury counts and rates from compensation or insurance records over long periods without auditing definitional breaks or revisions. Comparisons of compensation systems note under-reporting as a shared challenge [14]. Japanese studies have examined severity by occupation and age in nationwide data [15] and individual risk factors for occupational accidents [16]. Those studies treat the underlying national counts as a stable reference, whereas our audit quantifies where that reference changes.",
     "National trend studies from Thailand [12] described injury counts and rates from compensation records over long periods without auditing definitional breaks or revisions. Comparisons of compensation systems note under-reporting as a shared challenge [14]. Japanese studies have examined severity by occupation and age in nationwide data [15] and individual risk factors for occupational accidents [16]. Those studies treat the underlying national counts as a stable reference, whereas our audit quantifies where that reference changes."),
    ("For analysts and practitioners we propose eight reading rules.",
     "For analysts and practitioners we propose eight reading rules, each derived directly from the audit findings above and not independently validated guidance."),
    ("Never splice published 2021 to 2022 without a scope note.",
     "Published 2021 values should not be spliced to 2022 values without the scope change and the restated series."),
    ("2. Do not add deaths to injuries. Headline injuries already include deaths. Use non-fatal cases as injuries minus deaths, as ILOSTAT does.",
     "2. Do not add deaths to injuries. Headline injuries already include deaths. For non-fatal cases subtract deaths from headline injuries (ILOSTAT non-fatal counts equal this difference in 2014-2015, the years verified)."),
    ("3. Treat the 2022-2025 separate COVID-19 tables as a separate series. They equal 117.86% to 3.68% of headline injuries. Adding them back gives hypothetical old-definition totals that cannot be compared with the current series.",
     "3. Treat the 2022-2025 separate COVID-19 tables as a separate series. They equal 117.86% to 3.68% of headline injuries, and their case definition is not documented in the frozen files. Adding them to headline injuries gives hypothetical combined totals that cannot be compared with the current series."),
    ("Rate changes can arise without any change in injuries, as in 2020 (dosuritsu +3.03%, injuries -0.39%).",
     "Rate changes can arise with little or no change in injuries, as in 2020 (dosuritsu +3.03%, injuries -0.39%)."),
    ("The audit cannot say whether these changes reflect prevention, reporting or workforce change.",
     "The audit cannot say whether these changes reflect prevention, reporting or workforce change. For international users, the same features affect any comparison that draws Japanese figures from ILOSTAT or other cross-national tables, because the ILOSTAT non-fatal series matches headline injuries minus deaths in 2014-2015 and the 2020-2021 COVID-19 scope change propagates to those data. For policy evaluation, using the published 2021 count would overstate the 2021 injury rise (14.31% against 4.37% restated) and the rate change by 9.94 percentage points, and an uncorrected 2024 dispatched-worker value would overstate 2020-2024 growth (44.92% against 36.00%)."),
    ("Implied denominators were reconstructed from four-decimal published rates and are not official denominator values, and the rate denominators come from a separate Labour Force Survey with different industry classification detail.",
     "Implied denominators were reconstructed from four-decimal published rates and are not official denominator values; a plus or minus 0.00005 rounding perturbation moved the 2021 denominator contribution by at most 0.02 percentage points and the 2014-2024 endpoint changes by at most 0.01 percentage points, but the reconstructed levels remain approximations. The rate denominators come from a separate Labour Force Survey with different industry classification detail."),
    ("The ILOSTAT external comparison covers only 2011-2015 and no external same-source comparison after 2016 was available.",
     "The ILOSTAT external comparison covers only 2011-2015 and no external same-source comparison after 2016 was available. The separate COVID-19 tables from 2023 onward do not state their threshold or scope in the frozen files, so combined totals are arithmetic illustrations only."),
    # Tables
    ("| Year | Deaths (published) | Injuries (published) | Deaths (excluding COVID-19) | Injuries (excluding COVID-19) | Senninritsu per 1,000 workers | Dosuritsu per million hours |",
     "| Year | Deaths (published) | Injuries (published) | Deaths (restated, excluding COVID-19) | Injuries (restated, excluding COVID-19) | Senninritsu per 1,000 workers | Dosuritsu per million hours |"),
    ("Published 2020 and 2021 values include COVID-19 work accidents and restated values exclude them. Rates are the published official values: senninritsu is injuries per 1,000 average workers and dosuritsu is injuries per million actual hours worked, both with Labour Force Survey denominators. No 2025 rate table was published in the frozen files.",
     "Published 2020 and 2021 values include COVID-19 work accidents and restated values exclude them; the restated columns are the comparable series. Rates are the published official values: senninritsu is injuries per 1,000 average workers and dosuritsu is injuries per million actual hours worked, both with Labour Force Survey denominators. No 2025 rate table was published in the frozen files."),
    ("### Table 2. COVID-19 definitional break and hypothetical old-definition totals, 2020-2025",
     "### Table 2. COVID-19 definitional break and hypothetical combined totals, 2020-2025"),
    ("**Panel B. Separate COVID-19 tables and hypothetical old-definition totals, 2022-2025**",
     "**Panel B. Separate COVID-19 tables and hypothetical combined totals, 2022-2025**"),
    ("| Year | Headline injuries (excluding COVID-19) | Separate COVID-19 table | Separate table as % of headline | Hypothetical old-definition total | Hypothetical total as % of headline |",
     "| Year | Headline injuries (excluding COVID-19) | Separate COVID-19 table | Separate table as % of headline | Hypothetical combined total | Hypothetical total as % of headline |"),
    ("Note: Restated values for 2020-2021 are the figures published in the 2022 and later workbooks. The 2022 separate COVID-19 table value is taken from the comparison column of the 2023 workbook. Hypothetical old-definition totals add the separate COVID-19 table to headline injuries as an illustration only and are not official figures.",
     "Note: Restated values for 2020-2021 are the figures published in the 2022 and later workbooks. The 2022 separate COVID-19 table value is taken from the comparison column of the 2023 workbook. Hypothetical combined totals add the separate COVID-19 table to headline injuries as an arithmetic illustration only and are not official figures; the frozen files do not document whether the separate tables share the 4-day threshold and scope of the 2020-2021 included cases."),
    ("Note: Values are the corrected series. Dispatched workers are counted at 1 June each year. With the erroneous 2024 injury value of 7,504, the 2024 share would be 5.53% and the 2020-2024 growth 44.92% instead of 36.00%. The correction notice revised nine entries in total, including not only numeric values.",
     "Note: Values are the corrected series. Dispatched workers are counted at 1 June each year. With the erroneous 2024 injury value of 7,504, the 2024 share would be 5.53% and the 2020-2024 growth 44.92% instead of 36.00%. The correction notice lists nine corrected items: the press release body (two pages), supplementary table 8 and seven reference-material items (industry comparisons and series, older-worker rate charts, age-adjusted rate charts and foreign-worker figures)."),
    ("Changes are year-on-year percentages as published or reconstructed. No rate table for 2025 was published.",
     "Changes are year-on-year percentages as published or reconstructed. A plus or minus 0.00005 perturbation of each printed rate changes the implied denominators by at most 0.005% and the year-on-year changes by at most 0.01 percentage points. No rate table for 2025 was published."),
]

for old, new in EDITS:
    n = text.count(old)
    assert n == 1, ("edit count", n, old[:90])
    text = text.replace(old, new)

# Figure captions: take the updated captions file and replace the embedded legends block
cap = (S3 / "figures" / "figure_captions.md").read_text(encoding="utf-8")
cap_body = cap.split("# Figure captions", 1)[1].strip()
cap_paras = [p.strip() for p in cap_body.split("\n\n") if p.strip()]
assert len(cap_paras) == 2 and cap_paras[0].startswith("**Figure 1.") and cap_paras[1].startswith("**Figure 2.")
mi = text.index("### Figure legends")
tail_old = text[mi:]
f1 = "Figure1_Japan_series_covid_correction.png"
f2 = "Figure2_Japan_rates_denominators_industry.png"
legends_new = ("### Figure legends\n\n" + cap_paras[0] + "\n\n![Figure 1](figures/" + f1 + ")\n\n"
               + cap_paras[1] + "\n\n![Figure 2](figures/" + f2 + ")\n")
text = text[:mi] + legends_new

# ---------------- references: drop 5 AJIM self-citations and renumber by first appearance ----------------
ref_start = text.index("## References")
ref_end = text.index("## Tables")
ref_block = text[ref_start:ref_end]
ref_lines = [l for l in ref_block.splitlines() if re.match(r"^\d+\. ", l)]
assert len(ref_lines) == 21, len(ref_lines)
old_refs = {}
for l in ref_lines:
    n = int(l.split(". ", 1)[0])
    old_refs[n] = l.split(". ", 1)[1].strip()
DROP = {8, 9, 11, 13, 17}
kept_old = [n for n in range(1, 22) if n not in DROP]
# first-appearance order in the body (before References)
body = text[:ref_start]
seen = []
for m in re.finditer(r"\[(\d+(?:,\d+)*)\]", body):
    for t in m.group(1).split(","):
        n = int(t)
        if n not in seen:
            seen.append(n)
assert set(seen) == set(kept_old), ("citation set mismatch", sorted(set(seen) ^ set(kept_old)))
assert len(seen) == len(kept_old) == 16
old2new = {old: i + 1 for i, old in enumerate(seen)}
print("old2new", old2new)
# renumber citation markers in body (handles [n] and [n,m] sequences; consecutive [1][2] stay separate)
def repl_marker(m):
    nums = [old2new[int(t)] for t in m.group(1).split(",")]
    return "[" + ",".join(str(x) for x in nums) + "]"
body_new = re.sub(r"\[(\d+(?:,\d+)*)\]", repl_marker, body)

def fix_ref(s):
    s = s.replace("doi:10.1002/", "https://doi.org/10.1002/")
    s = s.replace("doi:10.1016/", "https://doi.org/10.1016/")
    s = s.replace("doi:10.1093/", "https://doi.org/10.1093/")
    s = s.replace("doi:10.2486/", "https://doi.org/10.2486/")
    return s

new_ref_lines = ["## References", ""]
for new_n, old_n in enumerate(seen, 1):
    new_ref_lines.append(f"{new_n}. {fix_ref(old_refs[old_n])}")
# replace the block between ## References and ## Tables
text = body_new + "\n".join(new_ref_lines) + "\n\n" + text[ref_end:]

V03.write_text(text, encoding="utf-8", newline="\n")
lines = text.splitlines()
print("wrote", V03)
print("bytes", V03.stat().st_size, "lines", len(lines), "sha256", hashlib.sha256(V03.read_bytes()).hexdigest())
m = re.search(r"## Abstract\n(.*?)\n## Introduction", text, re.S)
abs_txt = m.group(1).split("**Keywords:**")[0]
abs_words = len(re.findall(r"\S+", abs_txt))
mi2 = text.index("## Introduction")
md2 = text.index("## Declarations")
body_wo = len(re.findall(r"\S+", "\n".join(l for l in text[mi2:md2].splitlines() if not l.startswith("#"))))
body_in = len(re.findall(r"\S+", text[mi2:md2]))
print("abstract_words", abs_words, "body_words", body_wo, "incl_headings", body_in)
print("tables", len(re.findall(r"^### Table \d+\.", text, re.M)), "refs", len(re.findall(r"^\d+\. ", text[ref_start:text.index('## Tables')], re.M)))
# verify first appearance is 1..16
seen2 = []
for mm in re.finditer(r"\[(\d+(?:,\d+)*)\]", text[:text.index("## References")]):
    for t in mm.group(1).split(","):
        n = int(t)
        if n not in seen2:
            seen2.append(n)
print("first_appearance", seen2)
for kw in ("old-definition", "contributed", "doi:", "South Korean construction"):
    print("residual", kw, text.count(kw))
