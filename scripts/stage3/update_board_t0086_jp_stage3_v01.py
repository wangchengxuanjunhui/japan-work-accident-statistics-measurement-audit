# -*- coding: utf-8 -*-
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts")
import board

text = board.read_text()
tasks = board.parse_tasks(text)
t = board.find(tasks, "T-0086")
add = ("；round-028 候选 1 日本劳动灾害统计测量审计 阶段 3 v0.1 英文主稿完成"
       "（Manuscript_draft_v0.1.md 256 行 39,423 字节，AJIM Research Article 盲审主文件，摘要 248 词，正文 3,684 词，"
       "4 表，21 条 AMA 文献含 8 条 AJIM 自引，13/13 VERIFIED，STROBE v1 34 项 33 Reported 与 1 N/A，"
       "补充表 S1 至 S6，数字对账 166 项 0 失败，六份文档三过主稿 AI 率 39.1，Title Page 独立，"
       "paper_quality_gate 78/100 属缺图件与门 B 的 v0.1 预期，未投稿未上锁）")
if add not in t["阻塞原因"]:
    t["阻塞原因"] = (t["阻塞原因"] or "") + add
    t["更新"] = board.now()
    board.write_tasks(text, tasks)
    board.audit("T-0086 ｜ 备注追加 round-028 候选 1 日本阶段 3 v0.1 主稿完成")
    print("updated")
else:
    print("already present")
print(t["阻塞原因"][-160:])
