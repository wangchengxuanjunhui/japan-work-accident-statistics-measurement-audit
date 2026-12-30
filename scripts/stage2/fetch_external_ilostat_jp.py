# -*- coding: utf-8 -*-
"""Fetch and freeze ILOSTAT Japan occupational injury indicators for the stage-2 external comparison.

Only the three public ILOSTAT bulk indicator files are fetched (public API, no key). Existing
files in _cache_ext are reused so repeated runs do not re-download. Writes
stage2_jp_source_manifest.json into 阶段2-B-日本劳动灾害统计测量审计.
"""
import os, json, hashlib, datetime, urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE_EXT = os.path.join(BASE, "_cache_ext")
OUT_DIR = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段2-B-日本劳动灾害统计测量审计"))
os.makedirs(CACHE_EXT, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

INDICATORS = {
    "INJ_FATL_SEX_MIG_NB_A": {
        "url": "https://rplumber.ilo.org/data/indicator/?id=INJ_FATL_SEX_MIG_NB_A&type=label&format=.csv",
        "desc": "ILOSTAT: Cases of fatal occupational injury by sex and migrant status (counts)",
    },
    "INJ_NFTL_SEX_MIG_NB_A": {
        "url": "https://rplumber.ilo.org/data/indicator/?id=INJ_NFTL_SEX_MIG_NB_A&type=label&format=.csv",
        "desc": "ILOSTAT: Cases of non-fatal occupational injury by sex and migrant status (counts)",
    },
    "INJ_FATL_SEX_MIG_RT_A": {
        "url": "https://rplumber.ilo.org/data/indicator/?id=INJ_FATL_SEX_MIG_RT_A&type=label&format=.csv",
        "desc": "ILOSTAT: Fatal occupational injuries per 100'000 workers by sex and migrant status (rates)",
    },
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


manifest = {
    "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "purpose": "Stage-2 external comparison for round-028 candidate 1 Japan MHLW work-accident audit",
    "files": {},
}
for iid, meta in INDICATORS.items():
    dst = os.path.join(CACHE_EXT, iid + ".csv")
    rec = {"url": meta["url"], "desc": meta["desc"]}
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        rec["action"] = "reused_frozen_cache"
    else:
        req = urllib.request.Request(meta["url"], headers={"User-Agent": "Mozilla/5.0 (research data fetch; round028-jp-stage2)"})
        with urllib.request.urlopen(req, timeout=180) as r:
            data = r.read()
            rec["http_status"] = r.status
        with open(dst, "wb") as f:
            f.write(data)
        rec["action"] = "downloaded"
    rec["bytes"] = os.path.getsize(dst)
    rec["sha256"] = sha256(dst)
    rec["retrieved_date"] = "2026-12-30"
    manifest["files"][iid] = rec

# Reference to stage 1 frozen manifest
s1_manifest = os.path.join(os.path.dirname(BASE), "stage1", "_cache", "..", "..", "..",
                           "阶段1-B-日本劳动灾害统计测量审计", "stage1_jp_source_manifest.json")
s1_manifest = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段1-B-日本劳动灾害统计测量审计", "stage1_jp_source_manifest.json"))
if os.path.exists(s1_manifest):
    b = open(s1_manifest, "rb").read()
    manifest["stage1_manifest"] = {"path": s1_manifest, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}

out = os.path.join(OUT_DIR, "stage2_jp_source_manifest.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)
print("wrote", out)
for k, v in manifest["files"].items():
    print(k, v["bytes"], v["sha256"][:12], v["action"])
