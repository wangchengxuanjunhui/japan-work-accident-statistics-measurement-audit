# -*- coding: utf-8 -*-
from pathlib import Path

p = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round028_japan\stage3\reconcile_stage3_v04_numbers_jp.py")
s = p.read_text(encoding="utf-8")
repl = [
    ("919c355c2a466dea", "43c50020698c8150"),
    ('check("C18", "body word counts 4,230 and 4,324 recorded", body_wo == 4230 and body_in == 4324, f"{body_wo},{body_in}")',
     'check("C18", "body word counts 4,228 and 4,322 recorded", body_wo == 4228 and body_in == 4322, f"{body_wo},{body_in}")'),
    ('"4,230 words" in tp', '"4,228 words" in tp'),
    ('"one printed rate at a time" in ms', '"each printed rate in turn" in ms'),
]
for a, b in repl:
    assert s.count(a) >= 1, a
    s = s.replace(a, b)
p.write_text(s, encoding="utf-8")
print("patched")
