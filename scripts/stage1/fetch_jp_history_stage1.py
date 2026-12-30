# -*- coding: utf-8 -*-
"""Download the 2014-2019 MHLW annual work-accident workbooks into the stage-1 frozen cache and hash them."""
import os, json, hashlib, time, urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "_cache")
os.makedirs(CACHE, exist_ok=True)
ROOT = "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/"
FILES = {
    "jp_14_kakutei.xls": ROOT + "14_kakutei.xls",
    "jp_15_kakutei.xls": ROOT + "15_kakutei.xls",
    "jp_16_kakutei.xls": ROOT + "16_kakutei.xls",
    "jp_17-kakutei.xls": ROOT + "17-kakutei.xls",
    "jp_18-kakutei.xls": ROOT + "18-kakutei.xls",
    "jp_19-16.xlsx": ROOT + "19-16.xlsx",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


meta = {"fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "files": {}}
for name, url in FILES.items():
    dst = os.path.join(CACHE, name)
    rec = {"url": url}
    t = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            b = r.read()
            rec["status"] = r.status
        if not os.path.exists(dst) or os.path.getsize(dst) != len(b):
            with open(dst, "wb") as f:
                f.write(b)
        rec["bytes"] = len(b)
        rec["sha256"] = sha256(dst)
        rec["seconds"] = round(time.time() - t, 2)
        print("OK", name, len(b), rec["seconds"], rec["sha256"][:16])
    except Exception as e:
        rec["status"] = "error"
        rec["error"] = str(e)
        rec["seconds"] = round(time.time() - t, 2)
        print("ERR", name, e)
    meta["files"][name] = rec

with open(os.path.join(BASE, "stage1_jp_history_fetch_meta.json"), "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)
print("saved stage1_jp_history_fetch_meta.json")
