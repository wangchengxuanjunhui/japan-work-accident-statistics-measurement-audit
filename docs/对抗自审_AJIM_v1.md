# 对抗自审记录（Gate B v1）· 日本厚生劳动省劳动灾害发生状况 2014–2025 测量审计

> 日期：2026-12-30 ｜ 候选：round-028 候选 1（P1，日本厚生劳动省劳动灾害发生状况 2014–2025 测量审计）｜ 目标刊：American Journal of Industrial Medicine（AJIM，Wiley-Liss，Research Article）｜ 起点稿：`Manuscript_draft_v0.2.md`（43,256 字节，268 行，SHA-256 `4d925a11f37492943b470b7e46fba5aee2b7715de801143b54b16b8aad92bff3`）与 `STROBE_checklist_en_v2_Japan.md`（6,242 字节，SHA-256 `d01a067bca4fda37b28488ccfee4be3080c7db76c9caf31d5e88fbb6f9d61056`）｜ 结束状态：五家不同厂商全部独立作答，五家 P0_REMAINS 均为 no，Ling 一家在报告内列 1 项 P0 经逐条裁决不成立（Table 1 与 Figure 1A 的 COVID-19 标签已在表注与图注写明），P1 共 15 项按裁决在 v0.3 修订，待 Gate B v2 复评确认 P0 清零。

## 一、门 B v1 设计

- 以 v0.2 与 STROBE v2 为对象，未改 v0.2 稿件。新建 `_src/round028_japan/stage3/build_gateB_prompt_jp_v1.py`，生成五份独立 prompt，含 AJIM 收录与分区与周期与 APC 信息、Aims & Scope 原文、Research Article 硬项、AJIM 2026-12-29 编辑初筛退件背景、研究摘要（v0.2 数值）、门禁证据、角色分工与四问。五份 prompt 分别 73,545、72,841、75,236、71,259、71,566 字符，身份串断言 0 命中（邮箱、单位、姓名、ORCID、电话均脱敏）。元数据 `gateB_jp_v1_prompts_meta.json`。调用脚本 `run_gateB_vendor_jp.py`（从 `~/.dsh/.credentials.yaml` 读密钥，不落盘不打印）与并行启动器 `run_gateB_jp_v1_all.py`。
- 五家不同厂商独立作答，均 `ok=true` 且 `finish_reason=stop`。原始回复、文本与 prompt 均存阶段 3 目录，汇总元数据 `gateB_jp_v1_meta.json`。

| 键 | 厂商与角色 | 模型 | 耗时秒 | 文本字符 | 文本 SHA-256 前 16 位 | prompt SHA-256 前 16 位 |
|---|---|---|---:|---:|---|---|
| deepseek | DeepSeek，对抗审稿 | deepseek-v4-pro | 141.6 | 8,588 | ceb5162d30b51eaf | 61e874b0a54aedb3 |
| kimi | Moonshot，独立对抗 | Pro/moonshotai/Kimi-K2.6（SiliconFlow） | 569.2 | 10,482 | 179e6b53bebc5384 | 9de8bb87f4f0586b |
| glm | 智谱，复核审稿 | zai-org/GLM-5.3（SiliconFlow） | 619.9 | 13,296 | 05678ca7a20cc125 | 42fd9530c873daf9 |
| ling | inclusionAI，快速独立 | inclusionAI/Ling-flash-2.0（SiliconFlow） | 45.0 | 7,692 | 7e7bdfe77f9707bc | d139db0ef226fd4f |
| qwen | 阿里巴巴，独立对抗 | Qwen/Qwen3.6-35B-A3B（SiliconFlow） | 72.3 | 8,936 | 4fb2751391830837 | 7d2ab2cc00624e09 |

- 角色分工：DeepSeek 为对抗角色，专找漏洞并反驳主结论，Kimi 与 Qwen 为独立对抗，GLM 为复核角色，逐项复算数字、对账与引用，Ling 为快速独立复核。五家互不引用，独立作答四问并列出 P0/P1/P2。

## 二、五家独立结论汇总

| 厂商 | 总体建议 | P0 | P0_REMAINS | P1 条数 | P2 条数 | 投稿适配判断 |
|---|---|---|---:|---:|---:|---|
| deepseek | Major revision | none | no | 3 | 6 | clear fit with major revision |
| kimi | Major revision | none | no | 5 | 4 | borderline |
| glm | Minor revision | none | no | 2 | 14 | borderline，重构后可 clear fit |
| ling | Major revision | 1（Table 1 标签，裁决不成立） | no | 4 | 3 | borderline |
| qwen | Major revision | none | no | 3 | 4 | borderline |

- 四问要点：五家一致认为贡献是一份可复现的跨源测量审计，量化了日本 MHLW 2014–2025 年劳动灾害统计的四项测量特征（2020–2021 年新冠口径台阶与 2022 年起的同系列重述、死伤含死亡导致的两条主序列重叠、2025 年 8 月 22 日订正集中于派遣劳动者、年千人率与度数率的劳动力调查分母）。GLM 逐项复算全部关键百分比、缺口、隐含分母、订正算术、Spearman 相关与六组对数线性趋势，未发现摘要、正文、表 1 至表 4、图注之间的数字矛盾。五家均认为结论强度大体未超证据（描述性、不归因因果、2025 年下降只描述不归因），明显强于把 1,057 至 700 读成单纯安全成功、把 2020–2021 上升读成真实恶化、把 2022 年 149,918 至 132,355 的回落读成突然改善、把死亡加进死伤或把率升读成伤害增加等最笨合理基准。适配判断为 clear fit 或 borderline 偏可送审，五家共同顾虑是 AJIM 2026-12-29 刚以编辑初筛退掉加拿大同类测量审计稿 AJIM-26-00619，读者优先级门槛严格，且本稿本刊自引比例偏高（8/21 = 38.1%）、国际监测意义与预防后果写得不充分。

## 三、P0 裁决

- Ling 唯一 P0（Table 1 的 Deaths/Injuries (excluding COVID-19) 列名未定义、Figure 1A 只写 restated 未区分新冠排除）经核对 v0.2 原稿：Table 1 表注已写明 `Published 2020 and 2021 values include COVID-19 work accidents and restated values exclude them`，Figure 1A 图注已写明 `Solid lines show restated values excluding COVID-19 work accidents，dashed lines with open diamonds show values as published in the 2020 and 2021 files, which include COVID-19 cases (shaded band)`。该 P0 与原文冲突，裁决不成立，不构成 P0。
- 虽不构成 P0，为消除任何阅读歧义，v0.3 仍采纳其澄清建议：Table 1 第 4 与第 5 列列名改为 `Deaths (restated, excluding COVID-19)` 与 `Injuries (restated, excluding COVID-19)`，表注加 `the restated columns are the comparable series`。Figure 1A 图注保留现有明示。
- 其余四家明确 P0 none 且 P0_REMAINS no。五家合计成立 P0 为 0 项，但存在多项 P1，按质量标准仍须修订并复评。

## 四、P1 逐条裁决与 v0.3 处理

| 编号 | 来源 | 意见 | 裁决 | 理由与 v0.3 处理 |
|---|---|---|---|---|
| A1 | DeepSeek P1-1、Kimi P1-3、GLM P1-1 | 2022–2025 单独新冠表的定义、阈值、可加性与出处未交代，`old-definition totals` 标签预设了与 2020–2021 纳入口径等价，2022 年表值 155,989 约为 2021 年缺口 19,332 的 8 倍未讨论，Methods A4 写 2022–2025 文件均附单独表，Table 2 注又写 2022 值取自 2023 文件对照列，前后不一致 | 成立 | v0.3 全面修订：`old-definition` 全文清除，改为 `hypothetical combined totals`（Table 2 标题、Panel B、列名、Results、Discussion、Figure 1B 图注与图中 Panel B 标题同步），Methods A4 与 Results 写明 2023–2025 文件附单独表、2022 值取自 2023 年对照列，Definitions 与 Limitations 写明单独表表头为「新型コロナウイルス感染症へのり患による死傷者」，冻结文件未载明其报告阈值与范围，是否与 2020–2021 纳入病例等价未有文档，Results 写明 155,989 约为 2021 缺口 19,332 的八倍、差异可能反映不同病例定义，Table 2 注同步。Figure 1 的 Panel B 标题重绘并重跑 250 项图件核验。 |
| A2 | DeepSeek P1-2、GLM P2-4、GLM P2-1、GLM P2-10 | 隐含分母由四位小数公布率反推，2020 与 2021 年分解项可能受舍入影响，须做舍入敏感性。A6 写对数分解，正文写 0.29 个百分点为简单差（4.66−4.37），对数分解为 0.28。趋势所用 2020–2021 为重述口径未写明。率表 2020–2021 的版本来源未说明 | 成立 | 新增离线舍入敏感性分析 `rounding_sensitivity_jp.py` → `stage3_v03_rounding_sensitivity_jp.json` 与 `rounding_sensitivity_jp.md`：每个公布率 ±0.00005。2021 简单差 0.282 至 0.296 个百分点（文中 0.28–0.30），对数项 0.270 至 0.283（0.27–0.28），2021 隐含工时变化 −0.28% 至 −0.27%，隐含劳动者变化 −0.005% 至 +0.004%，2020 度数率变化 3.03% 至 3.04%，2020 隐含工时 −3.33% 至 −3.32%，2014–2024 端点变化均 ≤0.01 个百分点。v0.3 Methods A6、Results 率段、Table 4 注与 Limitations 写入该敏感性并区分简单差 0.29 与对数分解 0.28。Methods A1 与 Results 首段写明趋势与变化用重述（去新冠）口径。Definitions 写明率表为 2024 年版 anzeninfo 表（表注写明 2020–2024 不含新冠），更早版本未冻结故不比较旧版率。 |
| A3 | DeepSeek P1-3、Kimi P1-4、Qwen P1-1（Ling P2、Qwen P2 同向） | 本刊自引 8/21 = 38.1% 过高，有堆引观感，要求减量或逐条说明 | 成立 | 按用户令「每篇投稿前本刊自引至少 3 条」保留与测量审计最直接的 3 条：Sears 2024（严重度阈值与 ICD 转换断点）、Huang 2020（监测金字塔与低报）、Sears 2022（暴露定义与报告阈值导致率估计偏差）。移除 Adhikari 2024、Odes 2026、Oliveri 2020、Jung 2023、Biswas 2024 及其 5 句引文，Introduction 与 Discussion 相应收紧。参考文献 21→16 条，本刊自引 3/16 = 18.75%，编号按首次出现重排为 1–16 并逐条校验。 |
| A4 | Kimi P1-1、GLM Q3.3/P2-3 | 「16 行业缺口之和精确等于总数，so the restatement consists of sector-by-sector removal without other sectoral changes」把必要当充分 | 成立 | v0.3 Methods A4 改为 `compatible with sector-by-sector removal`，Results 改为 `This is consistent with sector-by-sector removal of COVID-19 cases, although offsetting changes within sectors cannot be excluded.` |
| A5 | Kimi P1-2、DeepSeek P2-6 | 摘要与正文把 `ILOSTAT non-fatal cases equalled headline injuries minus deaths` 推广到全序列，实际仅 2014–2015 两年验证 | 成立 | 摘要改为 `In 2014-2015, ILOSTAT non-fatal cases equalled headline injuries minus deaths.`，Results 明写仅两年验证、依据工作表标题读作全序列含死亡、冻结序列 2016 年后无 ILOSTAT Japan 观测，Discussion 主发现与 Reading rule 2 同步限定为 2014–2015 已验证。 |
| A6 | Kimi P1-5、GLM P1-2 | 预防与政策转化不足，国际使用者受影响处未写，AJIM 读者优先级门槛下风险高 | 成立 | Introduction 首段补一句：该序列在重叠年份对应 ILOSTAT 非致死与致死计数，口径断点影响跨国比较。Discussion 预防段补两句：国际使用者与政策评价的具体后果（用公布 2021 年值会把死伤升幅写成 14.31% 对重述 4.37%，高估率变化 9.94 个百分点，未订正 2024 派遣值会把 2020–2024 增幅写成 44.92% 对 36.00%），ILOSTAT 非致死序列与主表减死亡在 2014–2015 一致，2020–2021 口径变化会传导到这些数据。 |
| A7 | Ling P1-1、Qwen P1-2 | 八条读数规则为命令式复述，过度宣称新颖性，摘要 Conclusions 堆叠注意事项 | 部分成立 | v0.3 规则段导语改为 `each derived directly from the audit findings above and not independently validated guidance`，规则 1 与规则 3 去掉命令式措辞，规则 5 改为 `with little or no change`。规则的 8 条结构与摘要 Conclusions 维持，因五家未一致要求删并，且摘要 249 词已近 250 上限，删并会丢信息。 |
| A8 | Ling P1-2 | 42.04% 与 76.20% 缺绝对数上下文 | 部分成立 | Results 原文已写净增 19,407 中 8,159 在保健卫生业。v0.3 全文 `contributed 42.04%` 改 `accounted for 42.04%`（摘要、Discussion、图注一致），避免因果化动词。 |
| A9 | Ling P1-3、Qwen P2-1 | `measurement audit` 未定义 | 成立 | Methods Study design 补定义：`defined here as a systematic cell-level reconciliation of published tables across editions, definitions and external sources`。 |
| A10 | Qwen P1-3 | 外部验证仅 2011–2015 | 部分成立 | 无法补 2016 年后 ILOSTAT 观测，已在 Limitations 写明无 2016 年后同源外部对照。v0.3 Results 补写冻结序列 2016 年后无 ILOSTAT Japan 观测，并在 Discussion 国际段写明该局限的含义，不虚构外部数据。 |
| A11 | GLM P2-1、DeepSeek P2-5、DeepSeek P2-8、Kimi P2-9 | 趋势口径未写明、`no study has quantified` 绝对表述、2025 downturn 措辞、OOXML 解析句放 Results | 成立 | 均在 v0.3 修订：趋势口径句入 Results 首段，`no study has quantified` 改 `the literature we found does not quantify`，标题改 `reported 2025 decline`，OOXML 解析句移入 Methods A3。 |
| A12 | DeepSeek P2-7、GLM P2-7 | 订正九处未逐项列出，只列四条 | 成立 | v0.3 Results 与 Table 3 注写明九处为报道发布正文两页、别表 8 与参考资料七项（行业比较与推移、高龄者率图两项、年龄调整率图两项、外国人劳动者），并说明分析表中实质数字变化为 Table 3 Panel A 四条。 |
| A13 | GLM P2-2、P2-12 | 拼接句非因果推论，规则 5 例证自相矛盾 | 成立 | v0.3 改写拼接句：口径已变故前后不可比，须用重述值，2022 单独表超过主表说明断点大且单靠口径注记不能恢复可比性。规则 5 改 `with little or no change in injuries`。 |
| A14 | GLM P2-6、Kimi P2-6 | 参考文献 DOI 格式为 `doi:` 而非 AJIM 指南的 `https://doi.org/`，文献 21 三个数据集只给一个 URL | 成立 | v0.3 全部期刊文献 DOI 改 `https://doi.org/...`，逐条断言，文献 21 给出三个数据集各自的 ILOSTAT CSV URL。 |
| A15 | GLM P2-9、P2-11、P2-8 | 补充表 S1–S5 正文未引、Figure 1D 括号难读、STROBE 13c 与 16c 状态注记不一致 | 成立 | v0.3 Methods Data sources 补引 `Supplementary Tables S1 to S5`，Figure 1D 图注改 `which include deaths: 1,057 in 2014, 972 in 2015`，STROBE v3 改 13c 与 16c 注记为与 Reported 状态一致的表述，第 15 行图注行锚点改 253–263 行（删 5 条文献后行号前移 5）。 |
| A16 | GLM P2-14、DeepSeek P1-2、GLM P2-5 | Methods 写 178 项脚本检查计数像内部审计日志，色标依赖颜色不利黑白印刷，引文内容判断只按元数据 | 部分成立 | v0.3 Methods 改 `All checks in the second script passed without failure (Supplementary Data)`。图件黑白可读性为 P2 排版项，Final submission 时统一检查非阻断，现图 1A 用实线圆点与虚线空心菱形、图 1B 用堆叠高度区分、图 2 用左轴与右轴线型区分并在图注写明轴与颜色。引文内容核验范围已在 Limitations 写明只读题录与摘要。 |

### 不成立的提法（逐条记录）

- Ling P0（Table 1 标签与 Figure 1A 图注未区分新冠）：与 v0.2 原表注及 Figure 1A 图注原文冲突，不成立。Table 1 列名澄清属格式改进，已采纳。
- Ling P2 称文献 9（Odes 2026）为 accepted manuscript 未发表：Crossref 记录为 Am J Ind Med 2026 年 69 卷 6 期 473–481 页并有 DOI 10.1002/ajim.70079，属实发表，且已在 v0.3 减自引中移除，不构成缺陷。
- Ling P2 称 Table 4 缺 implied hours 免责注：原表注已有 `They are not official denominator values`，v0.3 再加舍入敏感性说明。
- GLM Q3.4 称 2020 年例证与规则 5 原句矛盾：原句 `without any change in injuries` 确与 −0.39% 不符，已在 A13 修订为 `with little or no change`，该项成立并已处理，不属不成立。
- DeepSeek P2-4 称 12 个年度观测的 OLS p 值不应用作推断：稿件已明写 p 值仅供描述（`reporting p values as descriptive only`），维持描述性表述，不作推断性解释。

## 五、v0.3 修订与复核

- 新建 `_src/round028_japan/stage3/build_manuscript_v03_jp.py`，以 43 处定点替换、图注段落替换与参考文献重排生成 `Manuscript_draft_v0.3.md`（45,990 字节，263 行，SHA-256 `59f6c7156496537ad833aad01bd7548ef1bc2dff2f19f006cb738924a54472b1`）。摘要 249 词（≤250），关键词 5 个，正文 Introduction 至 Conclusions 4,144 词（含标题 4,238 词），4 表 2 图，16 条参考文献编号 1–16 首现顺序，AJIM 自引 3 条（refs 6–8，3/16 = 18.75%），盲审主文件无作者信息，无 `old-definition`、无 `contributed`、无 `doi:` 残留。v0.2 哈希未变。
- `build_strobe_v3_jp.py` 生成 `STROBE_checklist_en_v3_Japan.md`（6,274 字节，SHA-256 `ebfd21c0591b11b3...`）：34 子项 33 Reported、1 N/A（6b）、0 Partial，适用 33/33（100%），全部 33/34（97.1%），行锚点按 v0.3 263 行更新。
- `build_titlepage_v03_jp.py` 生成 `Title_Page_AJIM_v0.3.md`（2,653 字节，SHA-256 `becedec7662b07a4...`）：指标改 249 词、16 条文献（含 3 条 AJIM 自引）、4 表、2 图、正文 4,144 词、STROBE v3 文件名。
- 图件：修改 `make_figures_jp.py` Panel B 标题为 hypothetical combined totals 并对齐 4 处图注措辞后重生成 Figure 1（PNG 1,018,485 字节、TIFF 1,758,850 字节），Figure 2 未变。重跑 `build_figure_manifest_jp.py` 与 `verify_figures_jp.py`，250 项 0 失败。Figure 1 已 read_image 目检，Panel B 标题已更新且无重叠裁切。
- 舍入敏感性：`rounding_sensitivity_jp.py` 生成 `stage3_v03_rounding_sensitivity_jp.json` 与 `rounding_sensitivity_jp.md`，关键区间已写入 v0.3 并纳入对账。
- 数字对账：`reconcile_stage3_v03_numbers_jp.py` 运行 187 项 0 失败（A 66、B 58、C 31、D 15、F 10、G 12），输出 `stage3_v03_numbers_reconciliation.json`（25,958 字节，SHA-256 `249858bc2a385d4a...`）与 `Numbers_traceability_stage3_v03_Japan.md`（12,142 字节，SHA-256 `12058c50fe1fea9f...`）。
- 文档门禁与 `paper_quality_gate.py` 结果见 `stage3_v03_doc_gates_jp.json` 与本轮记录。

## 六、下一步

- 以 v0.3 与 STROBE v3 为对象做 Gate B v2 复评，不少于两家不同厂商并含至少一家未参加 v1 的新厂商（DeepSeek、GLM 与 ByteDance Seed），确认 P0 清零并逐条核对 v1 裁决是否落实，随后重跑 `paper_quality_gate.py` 达 PASS，进入门 A 逐页目检、门 C、公开仓库匿名回读一致、Cover Letter 与投稿包与 AJIM Research Exchange 提交。
