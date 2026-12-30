# -*- coding: utf-8 -*-
"""round-028 candidate 1 Japan stage 3: submission-lock and ledger scan for dedup and target-journal availability."""
import datetime
import hashlib
import json
import os

ROOT = r"C:\Users\ThinkBook\Desktop\MyAIWork"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.abspath(os.path.join(HERE, "..", "..", "..", "阶段3-B-日本劳动灾害统计测量审计"))
LOCK = os.path.join(ROOT, "_ops", "submission-locks.json")
LEDGER = os.path.join(ROOT, "投稿台账.md")

with open(LOCK, encoding="utf-8") as f:
    lj = json.load(f)
locks = lj["locks"]
locked = [v for v in locks.values() if v.get("state") == "locked"]
released = [v for v in locks.values() if v.get("state") != "locked"]

kw = ["日本", "Japan", "MHLW", "厚生劳动省", "労働災害", "劳动灾害", "労災", "rousai", "anzeninfo"]

hits = []
for v in locks.values():
    blob = json.dumps(v, ensure_ascii=False)
    for k in kw:
        if k in blob:
            hits.append({"key": v.get("key"), "state": v.get("state"), "kw": k})
            break

with open(LEDGER, encoding="utf-8", errors="replace") as f:
    ledger_text = f.read()
ledger_lines = ledger_text.splitlines()
ledger_hits = []
for i, line in enumerate(ledger_lines, 1):
    for k in kw:
        if k in line:
            ledger_hits.append({"line": i, "kw": k, "text": line[:200]})
            break


def outlet_of(v):
    return [t.get("outlet", "") for t in (v.get("targets") or {}).values() if t.get("outlet")]


locked_outlets = sorted({o for v in locked for o in outlet_of(v)})
all_outlets = sorted({o for v in locks.values() for o in outlet_of(v)})

res = {
    "scanned_at": datetime.datetime.now().isoformat(timespec="seconds"),
    "locks_file": LOCK,
    "locks_sha256_16": hashlib.sha256(open(LOCK, "rb").read()).hexdigest()[:16],
    "locks_updated": lj.get("updated"),
    "n_locks": len(locks),
    "n_locked": len(locked),
    "n_released": len(released),
    "keyword_hits_in_locks": hits,
    "ledger_file": LEDGER,
    "ledger_lines": len(ledger_lines),
    "ledger_sha256_16": hashlib.sha256(open(LEDGER, "rb").read()).hexdigest()[:16],
    "keyword_hits_in_ledger": ledger_hits,
    "locked_outlets": locked_outlets,
    "all_outlets": all_outlets,
}

cands = [
    "American Journal of Industrial Medicine",
    "Scandinavian Journal of Work",
    "Epidemiology and Health",
    "Journal of Public Health",
    "Occupational and Environmental Medicine",
    "Occupational Medicine",
    "Industrial Health",
    "Journal of Occupational Health",
    "Safety and Health at Work",
    "International Archives of Occupational and Environmental Health",
    "Annals of Work Exposures and Health",
    "Journal of Safety Research",
    "Injury Prevention",
    "Public Health",
    "Public Health Reports",
    "Frontiers in Public Health",
    "BMC Public Health",
    "Journal of Occupational Medicine and Toxicology",
    "Safety Science",
    "Medicine (Baltimore)",
    "Archives of Environmental & Occupational Health",
    "Journal of Occupational and Environmental Hygiene",
    "Journal of Occupational and Environmental Medicine",
]
res2 = {}
for c in cands:
    rel = [v for v in locks.values() if any(c.lower() in o.lower() for o in outlet_of(v))]
    res2[c] = {"n_total": len(rel),
               "locked": sum(1 for v in rel if v.get("state") == "locked"),
               "released": sum(1 for v in rel if v.get("state") != "locked")}
res["candidate_outlet_lock_status"] = res2
res["ledger_hits_for_candidates"] = {c: sum(1 for line in ledger_lines if c.lower() in line.lower()) for c in cands}

with open(os.path.join(OUT_DIR, "stage3_jp_journal_lock_scan.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)

print("locks", len(locks), "locked", len(locked), "released", len(released),
      "sha", res["locks_sha256_16"], "updated", res["locks_updated"])
print("ledger lines", len(ledger_lines), "sha", res["ledger_sha256_16"])
print("keyword hits in locks", len(hits), "in ledger", len(ledger_hits))
for h in ledger_hits:
    print("  L", h["line"], h["kw"], "|", h["text"][:100])
print("candidate status:")
for c, s in res2.items():
    print("  ", c, s, "ledger", res["ledger_hits_for_candidates"][c])
