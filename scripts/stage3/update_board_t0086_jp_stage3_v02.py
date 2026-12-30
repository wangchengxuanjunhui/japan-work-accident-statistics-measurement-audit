# -*- coding: utf-8 -*-
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts")
import board

text = board.read_text()
tasks = board.parse_tasks(text)
t = board.find(tasks, "T-0086")
add = ("；round-028 候选 1 日本劳动灾害统计测量审计 阶段 3 v0.2 两幅 600 dpi 图件与主稿嵌图完成"
       "（Figure 1 与 Figure 2 各 4016×6360 px 600 dpi PNG 与 TIFF 与图源 CSV 106 与 129 行与图注与 figure_sources.json，独立核验 250 项 0 失败，"
       "Manuscript_draft_v0.2.md 268 行 43,256 字节 4 表 2 图 3,703 词，STROBE v2，Title Page v0.2，数字对账 180 项 0 失败，"
       "七份文档三过主稿 AI 率 39.0，paper_quality_gate 92/100 仍待门 B，未投稿未上锁）")
if add not in t["阻塞原因"]:
    t["阻塞原因"] = (t["阻塞原因"] or "") + add
    t["更新"] = board.now()
    board.write_tasks(text, tasks)
    board.audit("T-0086 ｜ 备注追加 round-028 候选 1 日本阶段 3 v0.2 图件与主稿嵌图完成")
    print("updated")
else:
    print("already present")
print(t["阻塞原因"][-160:])
