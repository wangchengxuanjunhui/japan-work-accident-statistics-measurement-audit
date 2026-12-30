# -*- coding: utf-8 -*-
import datetime
import sys

sys.stdout.reconfigure(encoding="utf-8")
p = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\PROGRESS.md"
now = datetime.datetime.now()
ts = now.strftime("%Y-%m-%d %H:%M")
entry = (
    f"\n- {ts} ｜ 论文流水线轮次（自动事件）A 车道：08:0x 本地单次复测门户，Springer Nature 六入口为 2 个 HTTP 200"
    "（link.springer.com/journal/10694 2.54 秒、bmcpublichealth.biomedcentral.com 3.58 秒）与 4 个 HTTP 404"
    "（submission.springernature.com、submission.nature.com、www.springernature.com、jomtjournal.biomedcentral.com，0.77 至 1.04 秒），"
    "外部故障未缓解，按不无限重试原则未多路径空转、未重复推飞书、未投稿、未上锁，Frontiers 期刊页 HTTP 200（0.61 秒），"
    "ScholarOne bmjopen 与 oemed 与 jpubh 与 sjweh 四入口 HTTP 200（0.60 至 1.85 秒），JPH 投稿入口 mc.manuscriptcentral.com/oup/jph HTTP 200（0.60 秒），"
    "academic.oup.com/jpubhealth HTTP 403（0.67 秒），OEM 三页均 HTTP 403（0.64 至 1.61 秒），AJIM 投稿入口 authors.wiley.com/journal/AJIM HTTP 200（1.53 秒），"
    "Wiley Online Library 期刊页 HTTP 403（1.20 秒），结果存 阶段3-B-日本劳动灾害统计测量审计/portal_retest_stage3_jp_round_20261230_0800.json。"
    "按上一轮下一步完成 round-028 候选 1（P1，日本厚生劳动省劳动灾害发生状况 2014–2025 测量审计）阶段 3 门 B 五厂商对抗与四厂商复评（含新厂商）与 v0.3 与 v0.4 修订："
    "① 门 B v1：以 v0.2（43,256 字节 4d925a11…）与 STROBE v2 为对象，build_gateB_prompt_jp_v1.py 生成五份独立 prompt（71,259 至 75,236 字符，身份串 0 命中），"
    "deepseek-v4-pro 对抗 141.6 秒 8,588 字符、Kimi-K2.6 569.2 秒 10,482、GLM-5.3 复核 619.9 秒 13,296、Ling-flash-2.0 45.0 秒 7,692、Qwen3.6-35B-A3B 72.3 秒 8,936，"
    "五家 ok=true 与 stop 且 P0_REMAINS 均 no，Ling 一家所提 1 项 P0（Table 1 与 Figure 1A 标签）经表注与图注原文核对不成立，P1 共 15 项逐条裁决（含单独新冠表口径与出处、舍入敏感性、" 
    "本刊自引 8/21 降至 3 条、精确求和改为 compatible with、ILOSTAT 重叠限定 2014–2015、国际与预防转化、DOI 改 https://doi.org/ 等），记录 对抗自审_AJIM_v1.md（17,798 字节 eb370ce0…）与 gateB_jp_v1_meta.json；"
    "② v0.3：build_manuscript_v03_jp.py 43 处替换与文献 21→16 重排生成 Manuscript_draft_v0.3.md（45,990 字节 263 行 59f6c715…，摘要 249 词，正文 4,144 词，4 表 2 图，16 条文献本刊自引 3 条 refs 6–8 占 18.75%），"
    "Figure 1 Panel B 标题改 hypothetical combined totals 并重生成图件，图注 4 处对齐，verify_figures_jp 250 项 0 失败，build_strobe_v3_jp.py 生成 STROBE v3（6,274 字节 ebfd21c0…），Title Page v0.3，数字对账 187 项 0 失败；"
    "③ 门 B v2 复评：以 v0.3 与 STROBE v3 为对象，build_gateB_prompt_jp_v2.py 生成四份 prompt（73,848 至 74,484 字符），deepseek 对抗 291.0 秒 8,569 字符、Kimi 492.0 秒 5,892、GLM 复核 936.5 秒 13,846、ByteDance Seed-OSS-36B 新厂商 87.9 秒 6,517，"
    "四家 P0 none 与 P0_REMAINS no，P0 清零经 3 家 v1 原厂商加 1 家新厂商确认，DeepSeek 与 Kimi 无剩余 P1（Kimi 给 Accept），GLM 提 1 项新 P1（舍入敏感性区间未写扰动设计，联合取角下 log 上端可到 0.29、2020 度数率可到 3.02%），"
    "Seed 提 3 项 P1 中 2 项（2015 行业边界、2022 单独表八倍缺口）v0.3 原文已有不成立、1 项 comparison column 定义采纳，记录 对抗自审_AJIM_v2.md（13,607 字节 a41f12e4…）与 gateB_jp_v2_meta.json；"
    "④ v0.4：rounding_sensitivity_jp.py 改双设计重算（单率逐次 simple 0.28–0.29 pp 与 log 0.27–0.28 pp，联合 simple 0.28–0.30 与 log 0.26–0.29，2020 dosuritsu 3.02–3.04%，2020 小时 −3.34% 至 −3.32%），"
    "build_manuscript_v04_jp.py 18 处替换含 9.94 改 9.93、2020 分母措辞、ILOSTAT 传导改 would be expected to propagate、摘要加 2015–2024 并删 annual 保持 249 词、逗号拼接、rate 表限定 frozen files、规则标签、comparison column，"
    "生成 Manuscript_draft_v0.4.md（46,707 字节 263 行 43c50020…，摘要 249 词，正文 4,228 词含标题 4,322 词，16 条文献，无 9.94 与 old-definition 与 contributed），STROBE v4（2a64c6e5…，第 1b 项 249 词）、Title Page v0.4（e3dc4d22…），"
    "数字对账 v0.4 199 项 0 失败（A 66、B 58、C 31、D 15、F 10、G 12、H 7），输出 stage3_v04_numbers_reconciliation.json（27,480 字节 e6aee7c7…）与 Numbers_traceability_stage3_v04_Japan.md（12,837 字节 0a52aaca…）；"
    "⑤ 文档门禁：run_stage3_v04_doc_gates_jp.py 八份文档 writing_check 通过，gate_text FAIL 0 与 WARN 0，writing-gate 主稿 PASS（AI 率 38.8 low 低于 40，Title Page 25.4，STROBE 12.9，数字对账 53.8，图注 15.2，舍入敏感性 37.2，本记录 54.7，补充表 PASS_WITH_WARN 64.2），"
    "stage3_v04_doc_gates_jp.json（76,740 字节 7d799a2e…）all_pass true；paper_quality_gate.py 08:29 复跑创新性 40/40 与学术性 30/30 与论文质量 30/30 总分 100/100，结论 PASS（paper_quality_gate_stage3_v04.txt b312ef60…），未据此投稿；"
    "⑥ 记录 阶段3_v0.4_门B复评与修订与数字对账记录_20261230.md（7,558 字节 062229d2…）。未改 v0.2 与 v0.3 主稿及其 STROBE 与 Title Page、阶段 1 与阶段 2 全部文件与 6 个面板与 stage2_jp_results.json、创新性评估与目标刊推荐、其他候选目录与稿件与投稿包、公开仓库、投稿锁与投稿台账已有条目、看板其他条目、PENDING.md、期刊登记表与退稿处理车道文件，未投稿，未上锁，未推飞书。"
    "下一步：门 A 逐页目检（v0.4 排版 DOCX/PDF）、门 C 机械对账、公开仓库匿名回读一致、Cover Letter 与投稿包与提交前检查记录，按 AJIM Research Exchange 提交；每轮单次复测门户，DSH-MailWatch 继续值守 bmjopen-2026-133135 与 oemed-2026-111700 与 JPH-26-2273 等在审稿，无新增硬阻塞。\n"
)
with open(p, "r", encoding="utf-8") as f:
    cur = f.read()
assert "round-028 候选 1（P1，日本厚生劳动省劳动灾害发生状况 2014–2025 测量审计）阶段 3 门 B 五厂商对抗" not in cur
with open(p, "a", encoding="utf-8", newline="\n") as f:
    f.write(entry)
print("appended", len(entry), "chars at", ts)

# board T-0086 note
sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts")
import board  # noqa: E402

text = board.read_text()
tasks = board.parse_tasks(text)
t = board.find(tasks, "T-0086")
add = ("；round-028 候选 1 日本劳动灾害统计测量审计 阶段 3 门 B v1 五厂商对抗与 v2 四厂商复评（含新厂商 Seed）P0 清零与 v0.4 修订完成"
       "（v0.3：文献 21→16、本刊自引 3 条 18.75%、单独新冠表改 hypothetical combined、舍入敏感性与 ILOSTAT 重叠限定，对账 187 项 0 失败；"
       "v0.4：双设计舍入区间、9.94 改 9.93、2020 分母与 ILOSTAT 传导措辞、摘要 249 词，STROBE v4 与 Title Page v0.4，对账 199 项 0 失败，"
       "八份文档三过主稿 AI 率 38.8，paper_quality_gate PASS 100/100；未投稿未上锁未推飞书）")
if add not in t["阻塞原因"]:
    t["阻塞原因"] = (t["阻塞原因"] or "") + add
    t["更新"] = board.now()
    board.write_tasks(text, tasks)
    board.audit("T-0086 ｜ 备注追加 round-028 候选 1 日本阶段 3 门 B 复评与 v0.4 完成")
    print("board updated")
else:
    print("board already present")
