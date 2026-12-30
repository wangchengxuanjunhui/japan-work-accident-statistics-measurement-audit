# Rounding sensitivity of implied denominators and the 2020–2021 decomposition (Japan, 2026-12-30)

> Round: 2026-12-30 A-lane event, Gate B v1 response (DeepSeek P1-2, GLM P2-4) and Gate B v2 response (GLM P1-1). Input: `阶段2-B-日本劳动灾害统计测量审计/jp_rates_panel_2014_2024.csv`, printed four-decimal rates only. Script: `_src/round028_japan/stage3/rounding_sensitivity_jp.py`. Output: `stage3_v04_rounding_sensitivity_jp.json`. Offline, no network.

## Method

Implied denominators equal injuries divided by the published rate, so the implied worker and hour series inherit half of the last printed decimal of the rate. Both designs requested in Gate B v2 are computed. Design (a), one rate at a time: each printed rate is perturbed by ±0.00005 while the other rates of the comparison stay at their printed values. Design (b), joint worst case: all rates of the comparison are varied freely across their ±0.00005 intervals and every corner combination is evaluated. The 2021 decomposition is reported as the simple difference between the dosuritsu change (4.66%) and the restated injury change (4.37%) and as the logarithmic decomposition of Methods A6.

## Results

| Quantity | Nominal | One rate at a time | Joint worst case |
|---|---:|---:|---:|
| 2014 implied workers (thousand) | 52,489.8 | ±0.00005 of rate | 52,488.6 to 52,490.9 |
| 2024 implied workers (thousand) | 57,799.1 | ±0.00005 of rate | 57,797.8 to 57,800.3 |
| 2014 implied hours (million) | 107,014.3 | ±0.00005 of rate | 107,009.5 to 107,019.1 |
| 2024 implied hours (million) | 109,706.6 | ±0.00005 of rate | 109,702.1 to 109,711.0 |
| 2021 senninritsu change | +4.37% | +4.37% | +4.37% to +4.38% |
| 2021 dosuritsu change | +4.66% | +4.66% | +4.65% to +4.67% |
| 2021 implied hours change | −0.28% | −0.28% to −0.27% | −0.29% to −0.27% |
| 2021 implied workers change | −0.00% | −0.003% to +0.002% | −0.005% to +0.004% |
| 2021 simple-difference denominator term | 0.29 pp | 0.28 to 0.29 pp | 0.28 to 0.30 pp (0.276 to 0.302) |
| 2021 logarithmic denominator term | 0.28 pp | 0.27 to 0.28 pp | 0.26 to 0.29 pp (0.264 to 0.289) |
| 2020 dosuritsu change | +3.03% | 3.03% to 3.04% | 3.02% to 3.04% (3.024 to 3.042) |
| 2020 implied hours change | −3.33% | −3.33% to −3.32% | −3.34% to −3.32% (−3.336 to −3.319) |
| 2014–2024 endpoint changes | +3.11%, +10.75%, +10.11%, +2.52% | within 0.01 pp | within 0.01 pp |

## Interpretation

Under the joint worst-case design the reconstructed denominators move by at most 0.005%, the 2014–2024 endpoint changes by at most 0.01 percentage points, and the 2021 denominator contribution spans 0.28–0.30 percentage points as a simple difference and 0.26–0.29 percentage points as a logarithmic term. The nominal reading is unchanged: in 2021 the dosuritsu rose slightly more than restated injuries (positive denominator term of about 0.28–0.29 points), workers were flat to within ±0.005%, and in 2020 the dosuritsu rise of 3.03% sits on a 3.33% contraction in implied hours while injuries fell 0.39%. The manuscript reports the nominal values, distinguishes the simple-difference and logarithmic conventions, gives both perturbation designs in Results, Table 4 note and Limitations, and keeps the caveat that implied levels are reconstructed rather than official.
