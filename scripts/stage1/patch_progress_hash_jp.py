# -*- coding: utf-8 -*-
p = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\PROGRESS.md"
t = open(p, encoding="utf-8").read()
old = "阶段 1 简报（26,525 字节 5a245661…）"
new = "阶段 1 简报（26,606 字节 e6f7e958…）"
print("count", t.count(old))
t = t.replace(old, new)
open(p, "w", encoding="utf-8", newline="\n").write(t)
print("patched")
