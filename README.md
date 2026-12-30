# Japanese work accident statistics measurement audit, 2014-2025

Reproducible measurement audit of the Japanese annual work accident statistics
(労働災害発生状況) published by the Ministry of Health, Labour and Welfare
(MHLW) with frozen files covering the definitive values for 2014-2025, the
anzeninfo annual rate tables, the 22 August 2025 correction notice, the
definitions document and the reference long series, together with three
ILOSTAT Japan series as an external comparison.

## What the study does

- Reconciles 12 annual definitive workbooks (2014-2025), the 16-industry
  supplementary tables (2015-2025) and the two published incidence rates
  (senninritsu per 1,000 workers and dosuritsu per million hours worked).
- Quantifies the 2020-2021 COVID-19 definitional break: published values
  include COVID-19 work accidents and gaps of 18 and 89 deaths and 6,041
  (4.83%) and 19,332 (14.80%) injuries were removed by restatement from 2022.
- Shows that the published injury series (deaths and injuries with 4 or more
  days of absence) includes deaths: ILOSTAT non-fatal cases equal headline
  injuries minus deaths in 2014 (119,535 minus 1,057 = 118,478) and 2015
  (116,311 minus 972 = 115,339), and ILOSTAT fatal cases equal MHLW deaths in
  all five years 2011-2015.
- Quantifies the 22 August 2025 correction of the 2024 definitive figures
  (dispatched-worker injuries 7,504 to 7,042, -6.16%; deaths 13 to 14;
  headline totals 746 and 135,718 unchanged) and the dispatched-worker series
  2020-2024 (5,178 to 7,042, +36.00%).
- Reconstructs implied denominators from four-decimal printed rates: implied
  workers rose 52,489.8 to 57,799.1 thousand (+10.11%) and implied hours
  107,014.3 to 109,706.6 million (+2.52%) over 2014-2024, so senninritsu rose
  3.11% and dosuritsu 10.75%; in 2021 the dosuritsu rose 4.66% with 0.29
  percentage points from contracting hours despite injuries rising 4.37%.
- Describes the 16-industry structure: healthcare and sanitation injuries rose
  from 10,708 in 2015 to 18,867 in 2024 (+76.20%) and accounted for 42.04% of
  the net increase (52.52% over 2019-2024).
- Reports at least three robustness checks including the external ILOSTAT
  control and a rounding sensitivity of the reconstructed denominators.

## Repository layout

- `data/panels/`: 6 derived CSV panels (annual 2014-2025, 16-industry
  2015-2025, rates 2014-2024, COVID-19 and hypothetical totals, 2024
  correction and dispatched workers, ILOSTAT external comparison).
- `data/source_snapshots/`: 25 frozen official source files (22 MHLW
  files and 3 ILOSTAT Japan series) with byte sizes and SHA-256 hashes
  recorded in the stage manifests.
- `data/stage1/` and `data/stage2/`: stage 1 feasibility outputs and stage 2
  data dictionary, analysis plan, results, verification and source manifest.
- `figures/`: two 600 dpi figures (PNG and LZW TIFF), their source CSVs, figure
  captions and the figure source manifest.
- `docs/`: STROBE checklist versions, supplementary tables S1-S6, number
  traceability tables, literature search notes, Gate B review records and
  stage records.
- `gates/`: quality gate report, numbers reconciliation JSON files, proof and
  Gate A/C gate outputs, Gate B metadata and self-citation metadata.
- `scripts/`: extraction, verification, figure, reconciliation and gate scripts
  for stages 1-3. Scripts that contain author-identifying strings are excluded
  and listed in `public_repo_jp_stage_report.json`.

## Reproduction notes

All values derive from the frozen official files listed in Supplementary Table
S6; no value is imputed. The stage 2 independent verification script
(`scripts/stage2/verify_stage2_jp.py`, 178 checks) rebuilds the panel from the
frozen files with a second parsing path; the stage 3 reconciliation scripts in
`scripts/stage3/` check the manuscript numbers against the panels;
`scripts/stage3/verify_figures_jp.py` (250 checks) checks the figures against
their source CSVs. Python 3.14 with matplotlib and Pillow is used; LaTeX or
Word is not required for the checks.

## Notes

- This repository contains no manuscript copy and no author-identifying text.
- The audit describes the published Japanese aggregate series; it makes no
  causal claim and does not estimate incidence.
- Counts are published definitive values; 2020-2021 are shown as published and
  restated (COVID-19 excluded).
