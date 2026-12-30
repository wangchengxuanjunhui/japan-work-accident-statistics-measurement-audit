# -*- coding: utf-8 -*-
p = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-日本劳动灾害统计测量审计\2026-12-30-日本劳动灾害统计测量审计-阶段1正式查新与可行性简报.md"
t = open(p, encoding="utf-8").read()
a = "只写本阶段目录与 `PROGRESS.md` 一行，未改其他候选目录、投稿锁、投稿台账、看板、PENDING.md"
b = "只写本阶段目录、`_src/round028_japan/stage1` 脚本与缓存、`PROGRESS.md` 一行与看板 T-0086 备注，未改其他候选目录、投稿锁、投稿台账、看板其他条目、PENDING.md"
print("found", a in t)
t = t.replace(a, b)
open(p, "w", encoding="utf-8", newline="\n").write(t)
print("done, len", len(t))
