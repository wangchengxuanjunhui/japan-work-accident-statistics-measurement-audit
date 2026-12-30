# -*- coding: utf-8 -*-
import sys

sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts")
import board

text = board.read_text()
tasks = board.parse_tasks(text)
t = board.find(tasks, "T-0086")
add = ("；round-028 候选 1 日本厚生劳动省劳动灾害发生状况 2014–2025 测量审计 阶段 1 完成"
       "（冻结源 22 件，数据核对 198 项与修订核对 43 项均 0 失败，创新性自评 37/40，判定 GO 进入阶段 2，未投稿未上锁）")
if add not in t["阻塞原因"]:
    t["阻塞原因"] = (t["阻塞原因"] or "") + add
    t["更新"] = board.now()
    board.write_tasks(text, tasks)
    board.audit("T-0086 ｜ 备注追加 round-028 候选 1 日本阶段 1 完成")
    print("updated")
else:
    print("already present")
print(t["阻塞原因"][-160:])
