# Numbers traceability: stage 3 v0.5 (Japan MHLW work accident statistics measurement audit)

> Date: 2026-12-30. Manuscript: Manuscript_draft_v0.5.md. Script: `_src/round028_japan/stage3/reconcile_stage3_v05_numbers_jp.py`. Checks: 204, failed: 0.

## Summary by block

| Block | Checks | Failed |
|---|---:|---:|
| A. Stage-2 panel structure and source values | 66 | 0 |
| B. Derived computations and robustness | 58 | 0 |
| C. Manuscript structure, tables, figures and tokens | 26 | 0 |
| D. STROBE, supplementary tables and title page | 15 | 0 |
| F. Figures v0.3 | 10 | 0 |
| G. Gate B v1 adjudicated revisions | 12 | 0 |
| H. Gate B v2 revisions | 12 | 0 |

## Check ledger

| ID | Check | Result | Detail |
|---|---|---|---|
| A01 | main panel 12 rows 2014-2025 | PASS | 12 |
| A02 | published deaths vector | PASS | [1057, 972, 928, 978, 909, 845, 802, 867, 774, 755, 746, 700] |
| A03 | published injuries vector | PASS | [119535, 116311, 117910, 120460, 127329, 125611, 131156, 149918, 132355, 135371, |
| A04 | restated deaths vector | PASS | [1057, 972, 928, 978, 909, 845, 784, 778, 774, 755, 746, 700] |
| A05 | restated injuries vector | PASS | [119535, 116311, 117910, 120460, 127329, 125611, 125115, 130586, 132355, 135371, |
| A06 | COVID gaps only 2020-2021 | PASS |  |
| A07 | 2020 gap 18 deaths and 6,041 injuries | PASS |  |
| A08 | 2021 gap 89 deaths and 19,332 injuries | PASS |  |
| A09 | 2020 gap pct 4.83 | PASS |  |
| A10 | 2021 gap pct 14.80 | PASS |  |
| A11 | rates present 2014-2024 and blank 2025 | PASS |  |
| A12 | senninritsu vector | PASS |  |
| A13 | dosuritsu vector | PASS |  |
| A14 | industry panel 176 rows (16 x 11) | PASS |  |
| A15_2015_n | industry 2015 16 rows | PASS | 16 |
| A15_2015_d | industry 2015 deaths sum = main restated | PASS |  |
| A15_2015_i | industry 2015 injuries sum = main restated | PASS |  |
| A15_2016_n | industry 2016 16 rows | PASS | 16 |
| A15_2016_d | industry 2016 deaths sum = main restated | PASS |  |
| A15_2016_i | industry 2016 injuries sum = main restated | PASS |  |
| A15_2017_n | industry 2017 16 rows | PASS | 16 |
| A15_2017_d | industry 2017 deaths sum = main restated | PASS |  |
| A15_2017_i | industry 2017 injuries sum = main restated | PASS |  |
| A15_2018_n | industry 2018 16 rows | PASS | 16 |
| A15_2018_d | industry 2018 deaths sum = main restated | PASS |  |
| A15_2018_i | industry 2018 injuries sum = main restated | PASS |  |
| A15_2019_n | industry 2019 16 rows | PASS | 16 |
| A15_2019_d | industry 2019 deaths sum = main restated | PASS |  |
| A15_2019_i | industry 2019 injuries sum = main restated | PASS |  |
| A15_2020_n | industry 2020 16 rows | PASS | 16 |
| A15_2020_d | industry 2020 deaths sum = main restated | PASS |  |
| A15_2020_i | industry 2020 injuries sum = main restated | PASS |  |
| A15_2021_n | industry 2021 16 rows | PASS | 16 |
| A15_2021_d | industry 2021 deaths sum = main restated | PASS |  |
| A15_2021_i | industry 2021 injuries sum = main restated | PASS |  |
| A15_2022_n | industry 2022 16 rows | PASS | 16 |
| A15_2022_d | industry 2022 deaths sum = main restated | PASS |  |
| A15_2022_i | industry 2022 injuries sum = main restated | PASS |  |
| A15_2023_n | industry 2023 16 rows | PASS | 16 |
| A15_2023_d | industry 2023 deaths sum = main restated | PASS |  |
| A15_2023_i | industry 2023 injuries sum = main restated | PASS |  |
| A15_2024_n | industry 2024 16 rows | PASS | 16 |
| A15_2024_d | industry 2024 deaths sum = main restated | PASS |  |
| A15_2024_i | industry 2024 injuries sum = main restated | PASS |  |
| A15_2025_n | industry 2025 16 rows | PASS | 16 |
| A15_2025_d | industry 2025 deaths sum = main restated | PASS |  |
| A15_2025_i | industry 2025 injuries sum = main restated | PASS |  |
| A16 | rates panel 11 rows | PASS |  |
| A17 | implied workers 2014 = 52,489.8 and 2024 = 57,799.1 | PASS |  |
| A18 | implied hours 2014 = 107,014.3 and 2024 = 109,706.6 | PASS |  |
| A19 | 2021 implied workers 56,289.6 -> 56,289.5 | PASS |  |
| A20 | 2020/2021 implied hours | PASS |  |
| A21 | covid panel 4 rows 2022-2025 | PASS |  |
| A22 | separate COVID values | PASS |  |
| A23 | hypothetical totals | PASS |  |
| A24 | covid pct of main | PASS |  |
| A25 | hyp pct of main | PASS |  |
| A26 | haken panel 5 rows 2020-2024 | PASS |  |
| A27 | haken injuries | PASS |  |
| A28 | haken deaths | PASS |  |
| A29 | haken workers | PASS |  |
| A30 | haken shares | PASS |  |
| A31 | haken per 1000 | PASS |  |
| A32 | ILOSTAT panel 5 rows 2011-2015 | PASS |  |
| A33 | ILOSTAT fatal matches | PASS |  |
| A34 | ILOSTAT nonfatal matches 2014-2015 | PASS |  |
| B01 | 2014-2024 deaths -29.42% | PASS | -29.422894985808895 |
| B02 | 2014-2025 deaths -33.77% | PASS | -33.77483443708609 |
| B03 | 2024-2025 deaths -6.17% | PASS | -6.166219839142091 |
| B04 | 2014-2024 injuries +13.54% | PASS | 13.5382942234492 |
| B05 | 2014-2025 injuries +13.22% | PASS | 13.216212824695695 |
| B06 | 2024-2025 injuries -0.28% | PASS | -0.2836764467498784 |
| B07 | 2020 gap 6,041 / 125,115 = 4.83% | PASS |  |
| B08 | 2021 gap 19,332 / 130,586 = 14.80% | PASS |  |
| B09 | 2020 gap totals reconcile | PASS |  |
| B10 | 2021 gap totals reconcile | PASS |  |
| B11 | COVID separate shares | PASS |  |
| B12 | hypothetical totals = main + covid | PASS |  |
| B13 | hypothetical pct | PASS |  |
| B14 | haken correction -462 / -6.16% | PASS |  |
| B15 | 2024 haken share 5.19% vs 5.53% | PASS |  |
| B16 | haken growth 36.00% vs 44.92% | PASS |  |
| B17 | all injuries 2020-2024 +8.47% | PASS |  |
| B18 | haken workers 156->191 +22.44% | PASS |  |
| B19 | haken deaths share 1.88% | PASS |  |
| B20 | senninritsu 2014->2024 +3.11% | PASS |  |
| B21 | dosuritsu 2014->2024 +10.75% | PASS |  |
| B22 | implied workers +10.11% and hours +2.52% | PASS |  |
| B23 | 2021 senninritsu +4.37% equals injuries +4.37% | PASS |  |
| B24 | 2021 dosuritsu +4.66% and hours -0.28% | PASS |  |
| B25 | 2021 published injuries +14.31% and overstatement 9.93pp | PASS |  |
| B26 | 2020 dosuritsu +3.03% injuries -0.39% hours -3.33% | PASS |  |
| B27 | 2020 implied workers -0.70% | PASS |  |
| B28 | 2021 implied workers -0.00% | PASS |  |
| B29 | 0.29 percentage points = 4.66 - 4.37 | PASS |  |
| B30 | healthcare 2015->2024 +76.20% | PASS |  |
| B31 | all injuries 2015->2024 +16.69% | PASS |  |
| B32 | non-healthcare 2015->2024 +10.65% | PASS |  |
| B33 | healthcare net share 42.04% 2015-2024 | PASS |  |
| B34 | healthcare net share 52.52% 2019-2024 | PASS |  |
| B35 | 2019-2024 all injuries 135,611 or panel value | PASS |  |
| B36 | 2019 total 125,611 and healthcare 13,559 | PASS | 125611,13559 |
| B37 | healthcare 2019->2024 +39.15% and all +8.05% | PASS |  |
| B38 | healthcare shares 9.21 / 10.79 / 13.90 / 14.25 / 4.69pp | PASS |  |
| B39 | 2025 healthcare injuries 19,291 | PASS |  |
| B40 | 2025 healthcare deaths 18 vs 11 | PASS |  |
| B41 | 2025 construction deaths 214 -7.76% manufacturing 115 -19.01% land 80 -25.93% | PASS |  |
| B42 | 2025 agriculture 42 +55.56% and healthcare 18 +63.64% | PASS |  |
| B43 | 2025 injury changes -1.14 +4.94 +2.25 -4.05 -2.97 -8.91 +13.03 | PASS |  |
| B44 | 2014 tertiary 259/52,385 24.50% and 2015 tertiary 248/52,308 25.51% | PASS |  |
| B45 | 2025 top5 death share 73.43% construction 30.57% | PASS |  |
| B46 | R6 2014/2015 boundary encoded in results | PASS |  |
| B47 | trend 2014-2025 deaths -3.46 p=2.279e-07 R2=0.938 | PASS |  |
| B48 | trend 2014-2025 injuries +1.50 p=1.583e-06 R2=0.909 | PASS |  |
| B49 | trend 2014-2024 deaths -3.49 p=2.697e-06 R2=0.922 | PASS |  |
| B50 | trend 2014-2024 injuries +1.59 p=6.507e-06 R2=0.906 | PASS |  |
| B51 | trend ex2020-21 deaths -3.40 p=5.707e-07 R2=0.962 | PASS |  |
| B52 | trend ex2020-21 injuries +1.50 p=1.173e-05 R2=0.920 | PASS |  |
| B53 | Spearman 0.903 p=0.0003 and 0.745 p=0.0133 | PASS |  |
| B54 | R4 top5 inj shares 71.98/71.99/72.00/72.31 | PASS |  |
| B55 | R4 top5 death shares 77.98/76.09/78.15/73.43 | PASS |  |
| B56 | R4 construction 33.64/31.10/30.57 | PASS |  |
| B57 | R4 manufacturing 22.69/19.66/19.49 | PASS |  |
| B58 | R5 correction sensitivity matches | PASS |  |
| C01 | Table 1 has 12 data rows | PASS | 13 |
| C01_rows | Table 1 all 12 rows equal main panel | PASS |  |
| C02 | Table 2A rows equal main panel 2020-2021 | PASS | [['Year', 'Published deaths', 'Restated deaths', 'Death gap', 'Published injurie |
| C03 | Table 2B equals covid panel | PASS |  |
| C04 | Table 3A entries | PASS | [['Entry', 'Erroneous value', 'Corrected value', 'Change'], ['Dispatched-worker  |
| C05 | Table 3B equals haken panel | PASS |  |
| C06 | Table 4 equals rates panel | PASS |  |
| C07 | abstract 249 words <= 250 | PASS | 249 |
| C08 | 5 keywords | PASS | ['Occupational injuries', 'Population surveillance', 'Official statistics', 'Dat |
| C09 | 4 tables | PASS |  |
| C09b | Figure legends section with two captions | PASS |  |
| C09c | two figure images embedded and files exist | PASS |  |
| C09d | figure panels cited A-D in text | PASS |  |
| C10 | 16 references numbered 1..16 | PASS | 16 |
| C11 | reference numbers first appearance 1..16 | PASS |  |
| C11b | citation first appearance ascending 1..16 | PASS | [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16] |
| C12 | each reference has https URL or DOI | PASS |  |
| C13_ajim_6 | AJIM self-citation ref 6 present in body | PASS |  |
| C13_ajim_7 | AJIM self-citation ref 7 present in body | PASS |  |
| C13_ajim_8 | AJIM self-citation ref 8 present in body | PASS |  |
| C13 | AJIM self-citations 3 of 16 >= 3 | PASS |  |
| C14 | blind main file has no author name or email | PASS |  |
| C15 | all 121 manuscript number tokens present | PASS | [] |
| C16 | no 2025 rate claim | PASS |  |
| C17 | no causal claim word absent | PASS |  |
| C18 | body word counts 4,228 and 4,322 recorded | PASS | 4228,4322 |
| D01 | STROBE 34 item rows | PASS | 34 |
| D02 | STROBE Reported 33 / NA 1 / Partial 0 | PASS |  |
| D03 | STROBE summary counts stated | PASS |  |
| D04 | STROBE references manuscript hash | PASS |  |
| D05 | supp S1 12 rows | PASS | 12 |
| D06 | supp S2a and S2b 16 industries each | PASS |  |
| D07 | supp S3 rates 11 rows | PASS |  |
| D08 | supp S4a covid and S4b haken | PASS |  |
| D09 | supp S5 ilostat | PASS |  |
| D10 | supp S6 25 source rows | PASS |  |
| D11 | title page has corresponding email and ORCID | PASS |  |
| D12 | title page Research Article and running title | PASS |  |
| D13 | title page author contributions and COI | PASS |  |
| D14 | title page metrics match manuscript | PASS |  |
| D15 | STROBE rows 14a, 14b, 15 cite Figures 1-2 | PASS |  |
| F01 | figure_sources.json records two figures with matching PNG/TIFF hashes | PASS |  |
| F02 | figure verification 250 checks all pass | PASS | 250 |
| F03 | four figure files exist, 4016 x 6360, 600 dpi | PASS |  |
| F04 | source CSV rows 106 and 129 | PASS | (106, 129) |
| F05 | captions file has two captions and matches manifest hash | PASS |  |
| F06 | figure captions embedded in manuscript match captions file | PASS |  |
| F07 | figure script registered and hash matches | PASS |  |
| F08 | source panels hashed (six panels plus results JSON) | PASS |  |
| F09 | figure source values match frozen panels | PASS |  |
| F10 | caption number tokens appear in manuscript | PASS |  |
| G01 | old-definition label removed from manuscript | PASS |  |
| G02 | exact summation claim weakened | PASS |  |
| G03 | 2022 separate table provenance and scope caveat | PASS |  |
| G04 | rounding sensitivity numbers present | PASS |  |
| G05 | overlap claim qualified to 2014-2015 | PASS |  |
| G06 | DOI https format and 16 references | PASS |  |
| G07 | corrected items enumerated | PASS |  |
| G08 | international and prevention translation added | PASS |  |
| G09 | supplementary tables S1-S5 cited | PASS |  |
| G10 | accounted for 42.04% wording | PASS |  |
| G11 | rule 5 contradiction fixed | PASS |  |
| G12 | AJIM self-citation share 3/16 = 18.75% | PASS |  |
| H01 | exact 9.93 pp replaces 9.94 | PASS |  |
| H02 | comma splice fixed | PASS |  |
| H03 | rounding design documented | PASS |  |
| H04 | joint bounds present | PASS |  |
| H05 | ILOSTAT propagation tempered | PASS |  |
| H06 | 2020 denominator wording fixed | PASS |  |
| H07 | abstract healthcare window and 249 words | PASS |  |
| H08 | rate table qualifier fixed | PASS |  |
| H09 | rule label and after-2015 qualifier | PASS |  |
| H10 | prior-year comparison column clarified | PASS |  |
| H11 | separate-table sentence and industries wording | PASS |  |
| H12 | panel A note clarifies four changes and two unchanged totals | PASS |  |
| I01 | v0.5 Data availability names the live public repository URL | PASS |  |
| I02 | v0.5 is v0.4 with the Data availability sentence changed only | PASS |  |
| I03 | Title Page v0.5 names the public repository URL and STROBE v5 | PASS |  |
| I04 | STROBE v5 cites Manuscript_draft_v0.5.md and 263 lines | PASS |  |
| I05 | supplementary v0.5 is v0.4 with S5 note pipes escaped only | PASS |  |
