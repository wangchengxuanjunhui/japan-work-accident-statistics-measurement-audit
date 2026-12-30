# -*- coding: utf-8 -*-
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts")
import board

text = board.read_text()
tasks = board.parse_tasks(text)
t = board.find(tasks, "T-0086")
add = ("；round-028 候选 1 日本厚生劳动省劳动灾害发生状况 2014–2025 测量审计 阶段 3 启动"
       "（新建阶段 3 目录，门户复测 Springer Nature 六入口 2 个 200 与 4 个 404，锁 76 条 locked 64 released 12 日本 0 命中，"
       "定刊首选 American Journal of Industrial Medicine 与备选 SJWEH 与保底 Epidemiology and Health，"
       "7 条 AJIM 本刊自引 7/7 VERIFIED 与 clear，创新性复评 38/40，三份文档门禁全过，"
       "paper_quality_gate 64/100 属开场预期，未投稿未上锁）")
if add not in t["阻塞原因"]:
    t["阻塞原因"] = (t["阻塞原因"] or "") + add
    t["更新"] = board.now()
    board.write_tasks(text, tasks)
    board.audit("T-0086 ｜ 备注追加 round-028 候选 1 日本阶段 3 启动")
    print("updated")
else:
    print("already present")
print(t["阻塞原因"][-220:])
