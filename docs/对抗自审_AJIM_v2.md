# 对抗自审记录（Gate B v2 复评）· 日本厚生劳动省劳动灾害发生状况 2014–2025 测量审计

> 日期：2026-12-30 ｜ 候选：round-028 候选 1（P1，日本厚生劳动省劳动灾害发生状况 2014–2025 测量审计）｜ 目标刊：American Journal of Industrial Medicine（AJIM，Research Article）｜ 复评起点稿：`Manuscript_draft_v0.3.md`（45,990 字节，263 行，SHA-256 `59f6c7156496537ad833aad01bd7548ef1bc2dff2f19f006cb738924a54472b1`）与 `STROBE_checklist_en_v3_Japan.md`（6,274 字节，SHA-256 `ebfd21c0591b11b3...`）｜ 结束状态：四家不同厂商独立复评（含 1 家未参加 v1 的新厂商 ByteDance Seed），四家 P0 均为 none 且 P0_REMAINS 均为 no，P0 清零经 2 家原厂商加 1 家新厂商确认。DeepSeek 与 Kimi 无新 P1，GLM 提 1 项新 P1（舍入敏感性区间的扰动设计），Seed 提 3 项 P1（2 项已在 v0.3 文中，1 项为 comparison column 表述），全部在 v0.4 处理并重跑对账。

## 一、门 B v2 设计

- 以 v0.3 与 STROBE v3 为对象，未改 v0.3。新建 `_src/round028_japan/stage3/build_gateB_prompt_jp_v2.py`（复用 v1 的期刊背景、研究摘要与 Aims & Scope 原文），生成四份独立复评 prompt，含 v0.2→v0.3 修订说明与 v0.3 门禁证据，四份 prompt 分别 73,869、73,848、74,484、74,341 字符，身份串断言 0 命中。元数据 `gateB_jp_v2_prompts_meta.json`。并行启动器 `run_gateB_jp_v2_all.py`，调用脚本沿用 `run_gateB_vendor_jp.py`（从 `~/.dsh/.credentials.yaml` 读密钥，不落盘不打印）。
- 四家独立作答，均 `ok=true` 且 `finish_reason=stop`。原始回复、文本与 prompt 均存阶段 3 目录，汇总元数据 `gateB_jp_v2_meta.json`。

| 键 | 厂商与角色 | 模型 | 耗时秒 | 文本字符 | 文本 SHA-256 前 16 位 | prompt SHA-256 前 16 位 |
|---|---|---|---:|---:|---|---|
| deepseek | DeepSeek，对抗复评（v1 原厂商） | deepseek-v4-pro | 291.0 | 8,569 | 245c8c9592040ed5 | 90f6794f060657d2 |
| kimi | Moonshot，独立复评（v1 原厂商） | Pro/moonshotai/Kimi-K2.6（SiliconFlow） | 492.0 | 5,892 | 142a592b8d9fecc5 | 307c53acf26bff8c |
| glm | 智谱，复核复评（v1 原厂商） | zai-org/GLM-5.3（SiliconFlow） | 936.5 | 13,846 | be32f22c7368a423 | f9fe8cbbc5f05a6c |
| seed | ByteDance Seed，新厂商独立复评（未参加 v1） | ByteDance-Seed/Seed-OSS-36B-Instruct（SiliconFlow） | 87.9 | 6,517 | e6c4ba6366580495 | 6b2fe43b7d195583 |

## 二、四家复评结论汇总

| 厂商 | 总体建议 | P0 | P0_REMAINS | v1 P1 是否改毕 | 新 P1 | 新 P2 |
|---|---|---|---:|---|---:|---:|
| deepseek | Minor revision | none | no | 3/3 已改 | 0 | 8 |
| kimi | Accept（before submission） | none | no | 5/5 已改 | 0 | 2 |
| glm | Minor revision | none | no | 2/2 已改 | 1（舍入敏感性区间设计） | 12 |
| seed | Minor revision | none | no | 新厂商，不适用 | 3（2 项 v0.3 已有，1 项 comparison column 表述） | 3 |

- 四问要点：四家一致认为 v0.3 的贡献、数字与结论强度成立。DeepSeek 逐项确认其 v1 三项 P1 已改毕（单独新冠表口径与出处、舍入敏感性 0.29 对 0.28 区分与扰动区间、本刊自引 3/16 = 18.75%），无剩余 P1。Kimi 逐项确认其 v1 五项 P1 已改毕（精确求和改为 compatible with、ILOSTAT 重叠限定 2014–2015、2022 单独表放大八倍已讨论、自引减到 3 条、预防与国际转化已补），无新 P1，总体建议 Accept。GLM 独立复算确认 v1 的 P0 裁决成立、其两项 P1 已改毕、七个修订簇均已落地，但指出舍入敏感性区间的扰动设计未写明且按其所述表述不可复现（新 P1-1）。Seed 作为首次阅读的新厂商给 Minor revision，P0 none，Clear fit，指出 3 项 P1 中两项（2015 年起 16 行业边界、2022 单独表约八倍）已在 v0.3 原文写出，其漏读经原文核对不成立，另一项 comparison column 定义可再清楚，已采纳。

## 三、P0 裁决

- 四家复评 P0 均为 none，P0_REMAINS 均为 no。v1 唯一被提出过的 P0（Ling 关于 Table 1 与 Figure 1A 标签）已由 GLM 在复评中明确确认「v1 的 P0 裁决成立，v0.3 的 Table 1 两列明写 restated, excluding COVID-19，表注与 Figure 1A 图注写明 published 与 restated 区分，无残留错标」。
- 结论：P0 清零成立，复评厂商数 4（≥2），其中 v1 原厂商 3 家、未参加 v1 的新厂商 1 家（ByteDance Seed），满足质量标准「修订稿复评至少 2 家含 1 家新厂商确认 P0 清零」。

## 四、P1 裁决与 v0.4 处理

| 编号 | 来源 | 意见 | 裁决 | 理由与 v0.4 处理 |
|---|---|---|---|---|
| B1 | GLM P1-1 | 舍入敏感性区间只在一种未说明的扰动设计下成立：文写「perturbing each printed rate by ±0.00005 moves the simple difference to 0.28–0.30 pp and the logarithmic term to 0.27–0.28 pp… 2020 dosuritsu 3.03–3.04%」未说明是单率逐次扰动还是联合取角，按其字面读法 log 上端可到 0.29、2020 dosuritsu 下端可到 3.02%、小时可到 −3.34% | 成立 | 重写 `rounding_sensitivity_jp.py` 同时计算两种设计：(a) 单率逐次扰动（其余率固定在印刷值），(b) 联合最坏情形（比较涉及的四个率在 ±0.00005 区间内取全部角点）。结果输出 `stage3_v04_rounding_sensitivity_jp.json` 与更新后的 `rounding_sensitivity_jp.md`：单率逐次 simple 0.28–0.29 pp、log 0.27–0.28 pp、2020 dosuritsu 3.03–3.04%、2020 小时 −3.33% 至 −3.32%，联合 simple 0.276–0.302（0.28–0.30）pp、log 0.264–0.289（0.26–0.29）pp、2020 dosuritsu 3.024–3.042（3.02–3.04）%、2020 小时 −3.336 至 −3.319（−3.34% 至 −3.32%）、2021 小时 −0.29% 至 −0.27%、2021 劳动者 −0.005% 至 +0.004%。v0.4 Methods A6、Results 率段、Table 4 注与 Limitations 明写两种设计并给保守的联合区间。 |
| B2 | GLM P2-3、DeepSeek P2-2 | Discussion 写 implied hours changing the dosuritsu by 0.29 pp in 2021 and by 3.03% in 2020，把 2020 净变化写成小时贡献 | 成立 | 成立。v0.4 Discussion 改为 `...by 0.29 percentage points in 2021 (0.28 in the logarithmic decomposition), and in 2020 the dosuritsu rose 3.03% while injuries fell 0.39% and implied hours fell 3.33%` |
| B3 | GLM P2-2、DeepSeek P1-2（v1 P1-2 延续） | 9.94 个百分点应为 9.93（精确 14.3051 − 4.3728 = 9.9323），且应写明是 senninritsu 变化而非泛称 rate change | 成立 | 成立。v0.4 Results 与 Discussion 两处改为 `overstate the 2021 senninritsu change by 9.93 percentage points`，全稿 9.94 清零，对账 B25 改按精确差 9.9323 断言。 |
| B4 | GLM P2-4、DeepSeek P2-8 | `The 2022 separate table exceeding the headline total shows the break is large` 把未载明口径的单独表当作断点大小 | 成立 | v0.4 改为 `shows that a large COVID-19 series sits outside the headline counts, and as currently documented the separate tables cannot be treated as part of the same case series.` |
| B5 | GLM P2-5、DeepSeek P2-1 | `the 2020-2021 COVID-19 scope change propagates to those data` 把 2014–2015 验证外推为必然 | 成立 | v0.4 改为 `would be expected to propagate to any international series that reproduces the published MHLW counts`。 |
| B6 | GLM P2-6、DeepSeek P2-7（v1 P2 延续） | 摘要缺 2015–2024 时间窗，且 STROBE 1b 写 248 词与摘要 249 词不一致 | 成立 | v0.4 摘要改 `Healthcare injuries grew 76.20% (2015-2024), accounting for 42.04% of the net increase.`，并以删 annual 一词保持摘要 249 词。STROBE v4 第 1b 项改 `Structured abstract of 249 words`。Title Page v0.4 与对账同步 249 词。 |
| B7 | Kimi P2-1、GLM P2-7 | Results 出现 `...in 2021), This is consistent...` 逗号拼接与首字母大写 | 成立 | v0.4 改为 `...in 2021). This is consistent...` |
| B8 | GLM P2-8 | Results 与 Table 4 注 `No rate table for 2025 was published` 缺 `in the frozen files` | 成立 | v0.4 三处统一为 `No rate table for 2025 was published in the frozen files.`，对账 H08 断言 3 处且旧句 0 处。 |
| B9 | GLM P2-11 | 八条 reading rules 中第 8 条面向机构属 reporting 而非 reading | 成立 | v0.4 改为 `eight reading and reporting rules`。 |
| B10 | DeepSeek P2-5、DeepSeek P2-6 | `industries other than healthcare` 不精确、`after 2016` 与数据止于 2015 不符 | 成立 | v0.4 改为 `industries other than healthcare and sanitation` 与 `after 2015 was available`。 |
| B11 | Seed P1-1 | `2023 comparison column` 对首次阅读者含义不清，建议写明是上一年对照列 | 成立 | v0.4 Table 2 注改 `the prior-year comparison column of the 2023 workbook, which prints 2022 alongside 2023`。 |
| B12 | Seed P1-2 | 2015 年起 16 行业边界未说明与 2014 第三产业合并不可比 | 不成立（原文已有） | v0.3 第 93 行已写 `The 2014 workbook reports the tertiary sector as a single aggregate row (259 deaths, 52,385 injuries, 24.50% of deaths) whereas the 2015 workbook splits it into eight subsectors... so the 16-industry series starts in 2015`，Reviewer 漏读，无需改动。 |
| B13 | Seed P1-3 | 2022 单独表约八倍于 2021 缺口未写入正文 | 不成立（原文已有） | v0.3 第 73 行已写 `The 2022 separate table is about eight times the 2021 COVID-19 gap (155,989 against 19,332)...`，Reviewer 漏读，无需改动。 |
| B14 | DeepSeek P2-3（v1 P2 延续） | Table 3 Panel A 6 行与正文 four substantive numeric changes 的关系可再明确 | 成立 | v0.4 Table 3 注加 `Panel A shows the four substantive numeric changes and the two unchanged headline totals.` |
| B15 | GLM P2-1、GLM P2-10、GLM P2-12、GLM P2-9 | STROBE 1b 词数（见 B6）、Figure legends 黑白可读性、STROBE 13b/13c/16c 状态、引文 12 的 `W S-Ohpm study` 疑为乱码 | 部分成立 | STROBE 1b 已改（B6）。`W S-Ohpm study` 经 paper_get 核对 Crossref/OpenAlex/Europe PMC 原记录，作者列为 `Yuto Fukui, Tomohisa Nagata, Kiminori Odagami, Koji Mori, on behalf of the W S-Ohpm study`，非乱码，不改。STROBE 13b/13c/16c 保留 Reported 并以注写明聚合表适配（若改 N/A，Reported 33/34 = 97.1% 会降至 30/34 = 88.2%），适配已在 STROBE 标题、6b 注与 Cover Letter 说明。图件黑白可读性为排版项，图注已写线型与标记，留待投稿校样确认。 |

### 不成立的提法（逐条记录）

- Seed P1-2（行业边界未说明）与 P1-3（八倍缺口未写正文）：v0.3 原文第 93 行与第 73 行已写明，Seed 漏读，不成立，不修改。
- GLM P2-10（文献 12 协作者组名乱码）：经 paper_get 返回原文作者列 `on behalf of the W S-Ohpm study`，原文即如此，不成立，不修改。
- Seed P2-3（Figure 1B 图注需并入 comparison column 定义）：v0.4 图注已写 `the 2022 value from the 2023 comparison column`，具体含义写入 Table 2 注与 Methods 即可，图注不再加长，不单独修改。
- DeepSeek P2-4（structural priorities 措辞）：v0.4 已改为 `two visible structural priorities in the published aggregates` 并限定 `accounted for 42.04% of the net increase in injuries`，保留 visible 的限定表述。

## 五、v0.3→v0.4 修订与复核

- 新建 `_src/round028_japan/stage3/build_manuscript_v04_jp.py`，以 18 处定点替换生成 `Manuscript_draft_v0.4.md`（46,707 字节，263 行，SHA-256 `43c50020698c815029603ab142bbac646bd4de2e3134c2fdff5ab41e9d5bef4d`）：摘要 249 词，5 关键词，正文 Introduction 至 Conclusions 4,228 词（含标题 4,322 词），4 表 2 图，16 条文献编号 1–16，本刊自引 3 条（refs 6–8，3/16 = 18.75%），无 9.94、无 old-definition、无 contributed、无 `doi:`、无 `after 2016`、无 `propagates to those data`。v0.3 哈希未变。
- `build_strobe_v4_jp.py` 生成 `STROBE_checklist_en_v4_Japan.md`（6,274 字节，SHA-256 `2a64c6e5d0cd835b...`），第 1b 项改 249 词、头部改 v0.4 263 行与新哈希，行锚点仍为 253–263 行，33 Reported、1 N/A、0 Partial。
- `build_titlepage_v04_jp.py` 生成 `Title_Page_AJIM_v0.4.md`（2,653 字节，SHA-256 `e3dc4d22ae5c1928...`）：摘要 249 词、16 条文献（含 3 条 AJIM 自引）、4 表、2 图、正文 4,228 词（含标题 4,322 词）、STROBE v4 文件名。
- 舍入敏感性：`rounding_sensitivity_jp.py` 改为双设计并输出 `stage3_v04_rounding_sensitivity_jp.json` 与更新版 `rounding_sensitivity_jp.md`，关键区间已写入 v0.4 并纳入对账。
- 数字对账：`reconcile_stage3_v04_numbers_jp.py` 运行 199 项 0 失败（A 66、B 58、C 31、D 15、F 10、G 12、H 7），输出 `stage3_v04_numbers_reconciliation.json`（27,480 字节，SHA-256 `e6aee7c70e8a1f12...`）与 `Numbers_traceability_stage3_v04_Japan.md`（12,837 字节，SHA-256 `0a52aaca98f90268...`）。
- 文档门禁与 `paper_quality_gate.py` 结果见 `stage3_v04_doc_gates_jp.json` 与本轮记录。

## 六、下一步

- 重跑 `paper_quality_gate.py` 达 PASS 后进入门 A 逐页目检、门 C 机械对账、公开仓库匿名回读一致、Cover Letter 与投稿包与投稿前检查记录，按 AJIM Research Exchange 提交。页面门户复测单次结果见 `portal_retest_stage3_jp_round_20261230_0800.json`（Springer Nature 六入口 2 个 200 与 4 个 404 未全通，AJIM 投稿入口 authors.wiley.com/journal/AJIM HTTP 200，Wiley 期刊页 403），Springer 侧在排稿继续等待门户恢复，不重复推送飞书。
