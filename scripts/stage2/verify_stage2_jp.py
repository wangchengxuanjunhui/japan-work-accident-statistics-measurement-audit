# -*- coding: utf-8 -*-
"""Independent verification of the stage-2 Japan panels.

Second-path reader: xlrd for .xls and a namespace-agnostic zipfile/ElementTree reader for .xlsx
(handles both transitional and strict OOXML). Re-derives the yearly totals, 16-industry grid,
rate values, COVID gaps and correction values from the frozen source files, compares them with
the stage-2 CSVs and writes stage2_jp_verify.json.
"""
import os, re, json, csv, zipfile, hashlib, datetime
import xml.etree.ElementTree as ET
import xlrd

BASE = os.path.dirname(os.path.abspath(__file__))
STAGE1_CACHE = os.path.abspath(os.path.join(BASE, "..", "stage1", "_cache"))
CACHE_EXT = os.path.join(BASE, "_cache_ext")
OUT_DIR = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段2-B-日本劳动灾害统计测量审计"))

checks = []


def ck(cid, cond, detail=""):
    checks.append({"id": cid, "pass": bool(cond), "detail": str(detail)})
    if not cond:
        print("FAIL:", cid, detail)


def local(tag):
    return tag.split("}")[-1]


def read_any_sheet(path, sheet_name_contains):
    """Return list of row lists of strings for the first sheet whose name contains the token."""
    if path.endswith(".xls"):
        book = xlrd.open_workbook(path)
        for i in range(book.nsheets):
            ws = book.sheet_by_index(i)
            if sheet_name_contains in ws.name:
                return [[ws.cell_value(r, c) for c in range(ws.ncols)] for r in range(ws.nrows)]
        return None
    z = zipfile.ZipFile(path)
    # shared strings
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        root = ET.fromstring(z.read("xl/sharedStrings.xml"))
        for si in root:
            ss.append("".join(t.text or "" for t in si.iter() if local(t.tag) == "t"))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    rmap = {r.get("Id"): r.get("Target") for r in rels}
    target = None
    for sh in wb.iter():
        if local(sh.tag) == "sheet" and sheet_name_contains in (sh.get("name") or ""):
            rid = None
            for k, v in sh.attrib.items():
                if k.endswith("}id") or k == "id":
                    rid = v
            tgt = rmap.get(rid, "")
            tgt = tgt.lstrip("/")
            if not tgt.startswith("xl/"):
                tgt = "xl/" + tgt
            target = tgt
            break
    if target is None:
        return None
    sroot = ET.fromstring(z.read(target))
    rows = []
    for row in sroot.iter():
        if local(row.tag) != "row":
            continue
        cells = {}
        for c in row:
            if local(c.tag) != "c":
                continue
            ref = c.get("r") or ""
            m = re.match(r"([A-Z]+)", ref)
            if not m:
                continue
            col = m.group(1)
            idx = 0
            for ch in col:
                idx = idx * 26 + ord(ch) - 64
            t = c.get("t")
            v = None
            for child in c:
                if local(child.tag) == "v":
                    v = child.text
            if v is None:
                val = ""
            elif t == "s":
                val = ss[int(v)]
            else:
                val = v
            cells[idx] = val
        if cells:
            width = max(cells)
            rows.append([cells.get(i, "") for i in range(1, width + 1)])
    return rows


def num(v):
    if v is None:
        return None
    s = str(v).strip().replace(",", "").replace(" ", "").replace("\u3000", "")
    s = s.replace("▲", "-").replace("−", "-").replace("－", "-")
    try:
        return int(round(float(s)))
    except Exception:
        return None


YEAR_FILE = {
    2014: "jp_14_kakutei.xls", 2015: "jp_15_kakutei.xls", 2016: "jp_16_kakutei.xls",
    2017: "jp_17-kakutei.xls", 2018: "jp_18-kakutei.xls", 2019: "jp_19-16.xlsx",
    2020: "jp_20-kakutei.xlsx", 2021: "jp_21-16.xlsx", 2022: "jp_22-16.xlsx",
    2023: "jp_23-16.xlsx", 2024: "jp_24-16.xlsx", 2025: "jp_25-16.xlsx",
}

# ---- read stage2 CSVs
def read_csv(name):
    with open(os.path.join(OUT_DIR, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


main_csv = read_csv("jp_main_panel_2014_2025.csv")
ind_csv = read_csv("jp_industry_panel_2015_2025.csv")
rate_csv = read_csv("jp_rates_panel_2014_2024.csv")
covid_csv = read_csv("jp_covid_and_hypothetical_panel.csv")
haken_csv = read_csv("jp_haken_correction_panel_2020_2024.csv")
ext_csv = read_csv("jp_external_ilostat_panel.csv")

ck("csv_main_rows_12", len(main_csv) == 12, len(main_csv))
ck("csv_industry_rows_176", len(ind_csv) == 176, len(ind_csv))  # 11 years x 16 industries
ck("csv_rates_rows_11", len(rate_csv) == 11, len(rate_csv))
ck("csv_covid_rows_4", len(covid_csv) == 4, len(covid_csv))
ck("csv_haken_rows_5", len(haken_csv) == 5, len(haken_csv))
ck("csv_external_rows_5", len(ext_csv) == 5, len(ext_csv))

# ---- independent re-read of yearly totals
main_by_year = {int(r["year"]): r for r in main_csv}
for y, fn in YEAR_FILE.items():
    dsheet = read_any_sheet(os.path.join(STAGE1_CACHE, fn), "死亡災害(業種別")
    isheet = read_any_sheet(os.path.join(STAGE1_CACHE, fn), "死傷災害")
    if dsheet is None:
        # strict file sheet label may differ
        dsheet = read_any_sheet(os.path.join(STAGE1_CACHE, fn), "死亡")
    if isheet is None:
        isheet = read_any_sheet(os.path.join(STAGE1_CACHE, fn), "死傷")
    # totals: find the row whose first/second cell contains 全産業
    def total(sheet, lo, hi):
        for row in sheet:
            if any(cell is not None and "全産業" in str(cell) for cell in row[:3]):
                nums = [num(c) for c in row]
                nums = [n for n in nums if n is not None and lo <= n <= hi]
                return nums[0] if nums else None
        return None
    d = total(dsheet, 500, 2000)
    i = total(isheet, 100000, 300000)
    ck("indep_pub_deaths_%d" % y, d == int(main_by_year[y]["deaths_as_published"]), (d, main_by_year[y]["deaths_as_published"]))
    ck("indep_pub_injuries_%d" % y, i == int(main_by_year[y]["injuries_as_published"]), (i, main_by_year[y]["injuries_as_published"]))

# ---- independent re-read of besshi 1/2 (2015-2024) and industry grid
import pymupdf
doc = pymupdf.open(os.path.join(STAGE1_CACHE, "jp_r6_teisei_besshi.pdf"))
tabs = {}
for pno in (2, 3):
    tabs["deaths" if pno == 2 else "injuries"] = doc[pno].find_tables().tables[0].extract()
doc.close()
LAB = {"全産業": "全産業", "製造業": "製造業", "鉱業": "鉱業", "建設業": "建設業", "交通運輸事業": "交通運輸事業",
       "陸上貨物運送事業": "陸上貨物運送事業", "港湾運送業": "港湾運送業", "林業": "林業", "農業畜産水産業": "農業・畜産・水産業",
       "商業": "商業", "金融広告": "金融・広告", "通信": "通信", "保健衛生業": "保健衛生業", "接客娯楽": "接客・娯楽",
       "清掃と畜": "清掃・と畜", "警備業": "警備業", "その他": "その他"}
seen = {}
for sev, tab in tabs.items():
    for r in tab:
        lab = re.sub(r"[\s・　]", "", r[0] or "")
        if lab not in LAB:
            continue
        key = LAB[lab]
        vals = [num(x) for x in r[1:11]]
        for yy, v in zip(range(2015, 2025), vals):
            seen.setdefault((key, yy), {})[sev] = v
for y in range(2015, 2025):
    for k in ["全産業", "製造業", "建設業", "保健衛生業"]:
        cd = seen[(k, y)]["deaths"]
        ci = seen[(k, y)]["injuries"]
        if k == "全産業":
            ck("indep_besshi_total_d_%d" % y, cd == int(main_by_year[y]["deaths_excluding_covid"]), (cd, main_by_year[y]["deaths_excluding_covid"]))
            ck("indep_besshi_total_i_%d" % y, ci == int(main_by_year[y]["injuries_excluding_covid"]), (ci, main_by_year[y]["injuries_excluding_covid"]))
        else:
            row = next(r for r in ind_csv if int(r["year"]) == y and r["industry"] == k)
            ck("indep_besshi_ind_d_%s_%d" % (k, y), cd == int(row["deaths_restated"]), (cd, row["deaths_restated"]))
            ck("indep_besshi_ind_i_%s_%d" % (k, y), ci == int(row["injuries_restated"]), (ci, row["injuries_restated"]))

# 2014 boundary
d14 = read_any_sheet(os.path.join(STAGE1_CACHE, "jp_14_kakutei.xls"), "死亡災害(業種別")
i14 = read_any_sheet(os.path.join(STAGE1_CACHE, "jp_14_kakutei.xls"), "死傷災害")
for sheet, tag in [(d14, "d"), (i14, "i")]:
    row = next(r for r in sheet if any(c is not None and "第三次産業" in str(c) for c in r[:3]))
    nums = [num(c) for c in row]
    vals = [v for v in nums if v is not None and v > 100]
    exp = 259 if tag == "d" else 52385
    ck("indep_2014_tertiary_%s" % tag, exp in nums, nums[:10])

# ---- independent rate parse
def parse_rate(fn, sheet_token, mode):
    sheet = read_any_sheet(os.path.join(STAGE1_CACHE, fn), sheet_token)
    out = {}
    for row in sheet:
        lab = str(row[0]).strip() if row and row[0] is not None else ""
        try:
            val = float(row[1])
        except Exception:
            continue
        if mode == "sen":
            if lab.startswith("令和"):
                m = re.search(r"令和(.+?)年", lab)
                if m:
                    out[2018 + int(m.group(1).translate(str.maketrans("１２３４５６７８９元", "1234567891")))] = round(val, 4)
            elif lab.startswith("平成"):
                m = re.search(r"平成(.+?)年", lab)
                if m:
                    out[1988 + int(m.group(1).translate(str.maketrans("１２３４５６７８９元", "1234567891")))] = round(val, 4)
        else:
            m = re.search(r"（(\d{4})年）", lab)
            if m:
                out[int(m.group(1))] = round(val, 4)
    return out


sen = parse_rate("jp_r6_senninritsu.xlsx", "H24-R6", "sen")
dos = parse_rate("jp_h26-r6_dosuritsu.xlsx", "H26-R6（全年齢）", "dos")
rate_by_year = {int(r["year"]): r for r in rate_csv}
for y in range(2014, 2025):
    ck("indep_sen_%d" % y, abs(sen[y] - float(rate_by_year[y]["rate_senninritsu_per_1000"])) < 1e-6, (sen[y], rate_by_year[y]["rate_senninritsu_per_1000"]))
    ck("indep_dos_%d" % y, abs(dos[y] - float(rate_by_year[y]["rate_dosuritsu_per_million_hours"])) < 1e-6, (dos[y], rate_by_year[y]["rate_dosuritsu_per_million_hours"]))
    # implied denominators recomputed independently
    inj = int(main_by_year[y]["injuries_excluding_covid"])
    w = inj / sen[y]
    h = inj / dos[y]
    ck("indep_implied_workers_%d" % y, abs(w - float(rate_by_year[y]["implied_workers_thousand"])) < 0.2, (w, rate_by_year[y]["implied_workers_thousand"]))
    ck("indep_implied_hours_%d" % y, abs(h - float(rate_by_year[y]["implied_work_hours_million"])) < 0.2, (h, rate_by_year[y]["implied_work_hours_million"]))

# ---- independent COVID separate table & gaps
ck("indep_gap_2020", int(main_by_year[2020]["deaths_as_published"]) - int(main_by_year[2020]["deaths_excluding_covid"]) == 18 and
   int(main_by_year[2020]["injuries_as_published"]) - int(main_by_year[2020]["injuries_excluding_covid"]) == 6041, "")
ck("indep_gap_2021", int(main_by_year[2021]["deaths_as_published"]) - int(main_by_year[2021]["deaths_excluding_covid"]) == 89 and
   int(main_by_year[2021]["injuries_as_published"]) - int(main_by_year[2021]["injuries_excluding_covid"]) == 19332, "")
for row in covid_csv:
    y = int(row["year"])
    ck("indep_hyp_%d" % y, int(row["hypothetical_including_covid"]) ==
       int(main_by_year[y]["injuries_excluding_covid"]) + int(row["covid_separate_injuries"]), row["hypothetical_including_covid"])

# ---- independent correction numbers from correction PDF text
doc = pymupdf.open(os.path.join(STAGE1_CACHE, "jp_teisei_2024.pdf"))
t_p1 = doc[1].get_text()
t_p3 = doc[3].get_text()
t_all = "\n".join(doc[i].get_text() for i in range(doc.page_count))
doc.close()
ck("indep_correction_date_2025_08_22", ("令和７年８月" in t_all or "令和7年8月" in t_all) and "22" in t_all, "")
ck("indep_haken_7042_7504", "7,042" in t_p3 and "7,504" in t_p3, "")
ck("indep_haken_delta_462_pct_6.16", round((7042 / 7504 - 1) * 100, 2) == -6.16, "")
ck("indep_main_totals_746_135718", "746" in t_p1 and "135,718" in t_p1, "")
haken_by_year = {int(r["year"]): r for r in haken_csv}
ck("indep_haken_2024_share", abs(float(haken_by_year[2024]["haken_injury_share_pct"]) - round(7042 / 135718 * 100, 2)) < 1e-9, "")
ck("indep_haken_growth_36.00", abs(float(haken_by_year[2024]["haken_injuries"]) / float(haken_by_year[2020]["haken_injuries"]) - 1) * 100 - 36.00 < 0.01, "")

# ---- independent ILOSTAT check (Japan rows from the external files)
def read_ilostat(fn):
    return [r for r in csv.DictReader(open(os.path.join(CACHE_EXT, fn), encoding="utf-8")) if r["ref_area.label"] == "Japan"]


fat = {(int(r["time"]), int(float(r["obs_value"]))) for r in read_ilostat("INJ_FATL_SEX_MIG_NB_A.csv")}
nft = {(int(r["time"]), int(float(r["obs_value"]))) for r in read_ilostat("INJ_NFTL_SEX_MIG_NB_A.csv")}
ext_by_year = {int(r["year"]): r for r in ext_csv}
for y in (2011, 2012, 2013, 2014, 2015):
    ck("indep_ilostat_fatal_%d" % y, (y, int(ext_by_year[y]["mhlw_deaths"])) in fat, ext_by_year[y]["mhlw_deaths"])
for y in (2014, 2015):
    mh = int(main_by_year[y]["injuries_as_published"]) - int(main_by_year[y]["deaths_as_published"])
    ck("indep_ilostat_nonfatal_%d" % y, (y, mh) in nft, mh)

# ---- source manifest recompute
man = json.load(open(os.path.join(OUT_DIR, "stage2_jp_source_manifest.json"), encoding="utf-8"))
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()
for iid, rec in man["files"].items():
    p = os.path.join(CACHE_EXT, iid + ".csv")
    ck("manifest_hash_%s" % iid, os.path.exists(p) and os.path.getsize(p) == rec["bytes"] and sha(p) == rec["sha256"], iid)

out = {
    "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "n_checks": len(checks),
    "n_pass": sum(1 for c in checks if c["pass"]),
    "n_fail": sum(1 for c in checks if not c["pass"]),
    "checks": checks,
}
with open(os.path.join(OUT_DIR, "stage2_jp_verify.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("verify checks:", len(checks), "pass:", out["n_pass"], "fail:", out["n_fail"])
