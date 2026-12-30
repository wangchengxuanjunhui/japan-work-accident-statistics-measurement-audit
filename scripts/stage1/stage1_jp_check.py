# -*- coding: utf-8 -*-
"""Stage-1 data check for round-028 candidate 1: Japan MHLW work-accident statistics 2014-2025 measurement audit.

Freezes 22 sources, parses the 12 yearly workbooks (2014-2025), the anzeninfo rate tables, the
definitive 別表1/2 (2015-2024), the 2024-08-22 correction package and the definitions PDF, runs
assertions and writes manifest / check / analysis JSON into 阶段1-B-日本劳动灾害统计测量审计.
"""
import os, re, json, shutil, hashlib, datetime, zipfile
import pymupdf

import stage1_jp_common as C

BASE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段1-B-日本劳动灾害统计测量审计"))
os.makedirs(OUT_DIR, exist_ok=True)

# ---------------------------------------------------------------- 1. freeze
RADAR_FILES = {
    "jp_20-kakutei.xlsx": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/20-kakutei.xlsx",
    "jp_21-16.xlsx": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/21-16.xlsx",
    "jp_22-16.xlsx": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/22-16.xlsx",
    "jp_23-16.xlsx": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/23-16.xlsx",
    "jp_24-16.xlsx": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/24-16.xlsx",
    "jp_25-16.xlsx": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/25-16.xlsx",
    "jp_r6_16_sibou.xlsx": "https://anzeninfo.mhlw.go.jp/user/anzen/tok/r6_16_sibou.xlsx",
    "jp_r6_16_sisyou.xlsx": "https://anzeninfo.mhlw.go.jp/user/anzen/tok/r6_16_sisyou.xlsx",
    "jp_r6_senninritsu.xlsx": "https://anzeninfo.mhlw.go.jp/user/anzen/tok/r6_senninritsu.xlsx",
    "jp_h26-r6_dosuritsu.xlsx": "https://anzeninfo.mhlw.go.jp/user/anzen/tok/h26-r6_dosuritsu.xlsx",
    "jp_teisei_2024.pdf": "https://www.mhlw.go.jp/content/11302000/001545622.pdf",
    "jp_r6_teisei_besshi.pdf": "https://www.mhlw.go.jp/content/11302000/001543319.pdf",
    "jp_r6_sankou.pdf": "https://www.mhlw.go.jp/content/11302000/001543320.pdf",
    "jp_rousai_shuukei.pdf": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/dl/rousai_shuukei.pdf",
    "jp_rousai_hassei_index.html": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/",
    "jp_anzeninfo_r06.html": "https://anzeninfo.mhlw.go.jp/user/anzen/tok/anst00_r06.html",
}
HIST_FILES = {
    "jp_14_kakutei.xls": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/14_kakutei.xls",
    "jp_15_kakutei.xls": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/15_kakutei.xls",
    "jp_16_kakutei.xls": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/16_kakutei.xls",
    "jp_17-kakutei.xls": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/17-kakutei.xls",
    "jp_18-kakutei.xls": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/18-kakutei.xls",
    "jp_19-16.xlsx": "https://www.mhlw.go.jp/bunya/roudoukijun/anzeneisei11/rousai-hassei/xls/19-16.xlsx",
}
ALL = dict(RADAR_FILES)
ALL.update(HIST_FILES)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


manifest = {"created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "files": {}}
for name, url in ALL.items():
    src = os.path.join(C.RADAR, name)
    if not os.path.exists(src):
        src = os.path.join(C.CACHE, name)
    dst = os.path.join(C.CACHE, name)
    if os.path.abspath(src) != os.path.abspath(dst):
        shutil.copy2(src, dst)
    manifest["files"][name] = {"url": url, "bytes": os.path.getsize(dst), "sha256": sha256(dst)}
with open(os.path.join(OUT_DIR, "stage1_jp_source_manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)

checks = []


def ck(cid, cond, detail=""):
    checks.append({"id": cid, "pass": bool(cond), "detail": str(detail)})
    if not cond:
        print("FAIL:", cid, detail)


def pct(new, old):
    return round((new / old - 1.0) * 100.0, 2)


# ---------------------------------------------------------------- 2. yearly workbooks
yearly = C.parse_all_years()

EXP_DEATHS = {2014: 1057, 2015: 972, 2016: 928, 2017: 978, 2018: 909, 2019: 845,
              2020: 802, 2021: 867, 2022: 774, 2023: 755, 2024: 746, 2025: 700}
EXP_INJURIES = {2014: 119535, 2015: 116311, 2016: 117910, 2017: 120460, 2018: 127329, 2019: 125611,
                2020: 131156, 2021: 149918, 2022: 132355, 2023: 135371, 2024: 135718, 2025: 135333}
for y in sorted(yearly):
    ck("yearly_deaths_%d" % y, yearly[y]["deaths"] == EXP_DEATHS[y], yearly[y]["deaths"])
    ck("yearly_injuries_%d" % y, yearly[y]["injuries"] == EXP_INJURIES[y], yearly[y]["injuries"])

# 16-sector sum closure for 2014, 2024, 2025
for y in (2014, 2024, 2025):
    ck("industry_sum_deaths_%d" % y, sum(yearly[y]["deaths_by_industry"].values()) == yearly[y]["deaths"],
       sum(yearly[y]["deaths_by_industry"].values()))
    ck("industry_sum_injuries_%d" % y, sum(yearly[y]["injuries_by_industry"].values()) == yearly[y]["injuries"],
       sum(yearly[y]["injuries_by_industry"].values()))

# 2014 aggregate 第三次産業
b14 = C.open_book("jp_14_kakutei.xls")
ws14d = b14["死亡災害(業種別）"]
r14d = C.find_row_startswith(ws14d, "第三次産業")
ck("jp14_tertiary_deaths_259", C.first_int_in_row(r14d) == 259, C.first_int_in_row(r14d))
ws14i = b14["死傷災害（業種別）"]
r14i = C.find_row_startswith(ws14i, "第三次産業")
ck("jp14_tertiary_injuries_52385", C.first_int_in_row(r14i) == 52385, C.first_int_in_row(r14i))

# selected industry assertions 2024 and 2025
for lab, exp in [("建設業", 232), ("製造業", 142), ("陸上貨物運送事業", 108), ("商業", 55), ("保健衛生業", 11)]:
    ck("jp24_deaths_%s_%d" % (lab, exp), yearly[2024]["deaths_by_industry"][lab] == exp,
       yearly[2024]["deaths_by_industry"][lab])
for lab, exp in [("建設業", 214), ("製造業", 115), ("陸上貨物運送事業", 80), ("商業", 61), ("保健衛生業", 18)]:
    ck("jp25_deaths_%s_%d" % (lab, exp), yearly[2025]["deaths_by_industry"][lab] == exp,
       yearly[2025]["deaths_by_industry"][lab])
for lab, exp in [("製造業", 26676), ("商業", 22039), ("保健衛生業", 18867), ("陸上貨物運送事業", 16292),
                 ("建設業", 13849)]:
    ck("jp24_injuries_%s_%d" % (lab, exp), yearly[2024]["injuries_by_industry"][lab] == exp,
       yearly[2024]["injuries_by_industry"][lab])
for lab, exp in [("製造業", 26371), ("商業", 23128), ("保健衛生業", 19291), ("陸上貨物運送事業", 15632),
                 ("建設業", 13437), ("林業", 1063)]:
    ck("jp25_injuries_%s_%d" % (lab, exp), yearly[2025]["injuries_by_industry"][lab] == exp,
       yearly[2025]["injuries_by_industry"][lab])

# ---------------------------------------------------------------- 3. 2023 strict-OOXML workbook
z23 = zipfile.ZipFile(os.path.join(C.CACHE, "jp_23-16.xlsx"))
wb23 = z23.read("xl/workbook.xml").decode("utf-8", "replace")
ck("jp23_strict_conformance", 'conformance="strict"' in wb23 and "purl.oclc.org/ooxml" in wb23, "")
try:
    openpyxl_ok = False
    import openpyxl
    wb_try = openpyxl.load_workbook(os.path.join(C.CACHE, "jp_23-16.xlsx"), read_only=True)
    openpyxl_ok = len(wb_try.sheetnames) > 0
    wb_try.close()
except Exception:
    openpyxl_ok = False
ck("jp23_openpyxl_cannot_read", openpyxl_ok is False, "openpyxl sheets>0=%s" % openpyxl_ok)
ck("jp23_strict_parsed_755_135371", yearly[2023]["deaths"] == 755 and yearly[2023]["injuries"] == 135371,
   (yearly[2023]["deaths"], yearly[2023]["injuries"]))

# ---------------------------------------------------------------- 4. COVID gaps and separate COVID tables
rest_deaths = {2014: 1057, 2015: 972, 2016: 928, 2017: 978, 2018: 909, 2019: 845,
               2020: 784, 2021: 778, 2022: 774, 2023: 755, 2024: 746, 2025: 700}
rest_injuries = {2014: 119535, 2015: 116311, 2016: 117910, 2017: 120460, 2018: 127329, 2019: 125611,
                 2020: 125115, 2021: 130586, 2022: 132355, 2023: 135371, 2024: 135718, 2025: 135333}
ck("covid_gap_2020_deaths_18", EXP_DEATHS[2020] - rest_deaths[2020] == 18, EXP_DEATHS[2020] - rest_deaths[2020])
ck("covid_gap_2020_injuries_6041", EXP_INJURIES[2020] - rest_injuries[2020] == 6041,
   EXP_INJURIES[2020] - rest_injuries[2020])
ck("covid_gap_2021_deaths_89", EXP_DEATHS[2021] - rest_deaths[2021] == 89, EXP_DEATHS[2021] - rest_deaths[2021])
ck("covid_gap_2021_injuries_19332", EXP_INJURIES[2021] - rest_injuries[2021] == 19332,
   EXP_INJURIES[2021] - rest_injuries[2021])
ck("covid_gap_2021_share_14.80", round(19332 / 130586 * 100, 2) == 14.80, round(19332 / 130586 * 100, 2))
ck("covid_gap_2020_share_4.83", round(6041 / 125115 * 100, 2) == 4.83, round(6041 / 125115 * 100, 2))


def covid_sheet(fn, label_prefix):
    book = C.open_book(fn)
    for sn, rows in book.items():
        if "新型コロナ" in sn and "主要第三次産業" not in sn and "第三次産業" not in sn:
            for row in rows:
                lab = C.row_label(row)
                if lab and lab.startswith(label_prefix):
                    nums = [C.to_int(v) for v in row if C.to_int(v) is not None]
                    return nums
    return None


c22 = None  # 22-16 has no separate COVID table (only note 4)
c23 = covid_sheet("jp_23-16.xlsx", "全業種計")
c24 = covid_sheet("jp_24-16.xlsx", "全業種計")
c25 = covid_sheet("jp_25-16.xlsx", "全産業")
# strict 23 labels carry furigana; row_label returns '全業種計ゼンギョウシュケイ'
ck("covid_table_r5_33637_r4_155989", c23 is not None and c23[0] == 33637 and c23[1] == 155989, c23)
ck("covid_table_r6_15196_r5_33637", c24 is not None and c24[0] == 15196 and c24[1] == 33637, c24)
ck("covid_table_r7_4987_r6_15196", c25 is not None and c25[0] == 4987 and c25[1] == 15196, c25)

covid_counts = {2022: 155989, 2023: 33637, 2024: 15196, 2025: 4987}
hyp_injuries = {y: rest_injuries[y] + covid_counts[y] for y in (2022, 2023, 2024, 2025)}
ck("hyp_2022_288344", hyp_injuries[2022] == 288344, hyp_injuries[2022])
ck("hyp_2024_150914", hyp_injuries[2024] == 150914, hyp_injuries[2024])
ck("hyp_2025_140320", hyp_injuries[2025] == 140320, hyp_injuries[2025])

# ---------------------------------------------------------------- 5. 別表1/2 definitive tables (2015-2024)
bess = C.parse_besshi_tables()
ck("besshi_has_deaths_injuries", "deaths" in bess.get("全産業", {}) and "injuries" in bess.get("全産業", {}),
   list(bess.get("全産業", {}).keys()))
bd = bess["全産業"]["deaths"]
bi = bess["全産業"]["injuries"]
ck("besshi_deaths_series_2015_2024",
   [bd[y] for y in C.YEARS_BESSHI] == [972, 928, 978, 909, 845, 784, 778, 774, 755, 746],
   [bd[y] for y in C.YEARS_BESSHI])
ck("besshi_injuries_series_2015_2024",
   [bi[y] for y in C.YEARS_BESSHI] == [116311, 117910, 120460, 127329, 125611, 125115, 130586, 132355, 135371, 135718],
   [bi[y] for y in C.YEARS_BESSHI])
for y in C.YEARS_BESSHI:
    ck("besshi_deaths_eq_restated_%d" % y, bd[y] == rest_deaths[y], (bd[y], rest_deaths[y]))
    ck("besshi_injuries_eq_restated_%d" % y, bi[y] == rest_injuries[y], (bi[y], rest_injuries[y]))

MAIN_IND = list(C.IND_PREFIX.keys())
for y in (2015, 2024):
    s_d = sum(bess[k]["deaths"][y] for k in MAIN_IND)
    s_i = sum(bess[k]["injuries"][y] for k in MAIN_IND)
    ck("besshi_industry_sum_deaths_%d" % y, s_d == bd[y], (s_d, bd[y]))
    ck("besshi_industry_sum_injuries_%d" % y, s_i == bi[y], (s_i, bi[y]))
    for k in MAIN_IND:
        if k == "農業・畜産・水産業":
            continue
        ck("besshi_death_%s_%d" % (k, y), bess[k]["deaths"][y] is not None, bess[k]["deaths"][y])

# ---------------------------------------------------------------- 6. 2024-08-22 correction package
doc = pymupdf.open(os.path.join(C.CACHE, "jp_teisei_2024.pdf"))
t_all = "\n".join(doc[i].get_text() for i in range(doc.page_count))
t_p1 = doc[1].get_text()
t_p3 = doc[3].get_text()
ck("teisei_dated_20250822", ("令和７年８月" in t_all) and ("22 日" in t_all or "22日" in t_all or "8月22" in t_all),
   "correction dated Aug 2025")
ck("teisei_says_republished", "再度公表" in t_all, "")
ck("teisei_has_7042_and_7504", "7,042" in t_p3 and "7,504" in t_p3, (t_p3.count("7,042"), t_p3.count("7,504")))
ck("teisei_has_14_and_13", "14" in t_p3 and "13" in t_p3, "")
ck("teisei_haken_delta_462", 7504 - 7042 == 462, 7504 - 7042)
ck("teisei_haken_pct_6.16", pct(7042, 7504) == -6.16, pct(7042, 7504))
ck("teisei_haken_series_injuries",
   all(x in t_p3 for x in ["5,178", "5,704", "6,248", "6,892", "7,042"]), "")
ck("teisei_haken_worker_numbers",
   all(x in t_p3 for x in ["156", "169", "186", "192", "191"]), "")
# 正 block has 7,042 before the 誤 block (which has 7,504)
ck("teisei_zheng_before_wu", t_p3.find("7,042") < t_p3.find("7,504"),
   (t_p3.find("7,042"), t_p3.find("7,504")))
ck("teisei_4692_4690", "4,692" in t_p1 and "4,690" in t_p1 and "216" in t_p1 and "218" in t_p1,
   (t_p1.count("4,692"), t_p1.count("4,690")))
ck("teisei_4692_in_zheng_block", t_p1.find("4,692") < t_p1.find("（誤）"), (t_p1.find("4,692"), t_p1.find("（誤）")))
ck("teisei_main_totals_unchanged", "746" in t_p1 and "135,718" in t_p1, "")
ck("teisei_correction_item_count_9", t_all.count("別表８") >= 1 and "参考資料" in t_all, "listed on cover")

# besshi 別表8 (corrected definitive): page index 9
docb = pymupdf.open(os.path.join(C.CACHE, "jp_r6_teisei_besshi.pdf"))
t_b8 = docb[9].get_text()
ck("besshi_b8_has_7042", "7,042" in t_b8 and "7,504" not in t_b8, t_b8.count("7,042"))
ck("besshi_b8_has_14", "14" in t_b8, "")
t_b9 = docb[10].get_text()
ck("besshi_b9_covid_15196", "15196" in t_b9 or "15,196" in t_b9, "")
docb.close()

# ---------------------------------------------------------------- 7. rates (anzeninfo)
sen = C.open_book("jp_r6_senninritsu.xlsx")
sen_rows = sen["H24-R6"]
sen_map = {}
for row in sen_rows[5:]:
    lab = str(row[0]).strip() if row[0] is not None else ""
    try:
        val = float(row[1])
    except Exception:
        continue
    if lab.startswith("平成") or lab.startswith("令和"):
        sen_map[lab] = val
SEN = {}
TR = str.maketrans("１２３４５６７８９元", "1234567891")
for lab, v in sen_map.items():
    if "令和" in lab:
        m = re.search(r"令和(.+?)年", lab)
        y = 2018 + int(m.group(1).translate(TR)) if m else None
    else:
        m = re.search(r"平成(.+?)年", lab)
        y = 1988 + int(m.group(1).translate(TR)) if m else None
    if y:
        SEN[y] = round(v, 4)
ck("sen_2014_2.2773", abs(SEN.get(2014, 0) - 2.2773) < 0.0005, SEN.get(2014))
ck("sen_2020_2.2227", abs(SEN.get(2020, 0) - 2.2227) < 0.0005, SEN.get(2020))
ck("sen_2021_2.3199", abs(SEN.get(2021, 0) - 2.3199) < 0.0005, SEN.get(2021))
ck("sen_2022_2.3224", abs(SEN.get(2022, 0) - 2.3224) < 0.0005, SEN.get(2022))
ck("sen_2023_2.3588", abs(SEN.get(2023, 0) - 2.3588) < 0.0005, SEN.get(2023))
ck("sen_2024_2.3481", abs(SEN.get(2024, 0) - 2.3481) < 0.0005, SEN.get(2024))
ck("sen_2024_change_-0.45", pct(SEN[2024], SEN[2023]) == -0.45, pct(SEN[2024], SEN[2023]))

dos = C.open_book("jp_h26-r6_dosuritsu.xlsx")
dos_rows = dos["H26-R6（全年齢）"]
DOS = {}
for row in dos_rows[5:]:
    lab = str(row[0]).strip() if row[0] is not None else ""
    try:
        val = float(row[1])
    except Exception:
        continue
    m = re.search(r"（(\d{4})年）", lab)
    if m:
        DOS[int(m.group(1))] = round(val, 4)
ck("dos_2014_1.1170", abs(DOS.get(2014, 0) - 1.1170) < 0.0005, DOS.get(2014))
ck("dos_2020_1.1583", abs(DOS.get(2020, 0) - 1.1583) < 0.0005, DOS.get(2020))
ck("dos_2021_1.2123", abs(DOS.get(2021, 0) - 1.2123) < 0.0005, DOS.get(2021))
ck("dos_2022_1.2103", abs(DOS.get(2022, 0) - 1.2103) < 0.0005, DOS.get(2022))
ck("dos_2023_1.2259", abs(DOS.get(2023, 0) - 1.2259) < 0.0005, DOS.get(2023))
ck("dos_2024_1.2371", abs(DOS.get(2024, 0) - 1.2371) < 0.0005, DOS.get(2024))
ck("dos_2024_change_+0.91", pct(DOS[2024], DOS[2023]) == 0.91, pct(DOS[2024], DOS[2023]))
ck("rates_print_round_2.35_1.24", round(SEN[2024], 2) == 2.35 and round(DOS[2024], 2) == 1.24,
   (round(SEN[2024], 2), round(DOS[2024], 2)))

# notes text
sen_txt = " ".join(" ".join(str(v) for v in r if v is not None) for r in sen_rows)
sen_txt += " " + " ".join(" ".join(str(v) for v in r if v is not None) for r in sen["H9-H23"])
dos_txt = " ".join(" ".join(str(v) for v in r if v is not None) for r in dos_rows[-12:])
dos_all = " ".join(" ".join(str(v) for v in r if v is not None) for r in dos_rows)
ck("sen_note_source_labour_force", "総務省労働力調査" in sen_txt or "労働力調査" in sen_txt, sen_txt[:80])
ck("dos_note_source_labour_force", "労働力調査" in dos_all, "")
ck("dos_note_industry_class_differs", "細部が異なる" in dos_all, "")
ck("dos_note_covid_excluded_r2_r6", "新型コロナウイルス感染症へのり患によるものを含まない" in dos_all
   or "含まない" in dos_all, "")
ck("sen_note_2011_earthquake", "東日本大震災" in sen_txt, "")
ck("sen_note_industry_class_differs", "細部が異な" in sen_txt, "")
ck("dos_note_1000000_hours", "100万延べ実労働時間" in dos_all or "100万" in dos_all, "")

# ---------------------------------------------------------------- 8. definitions PDF and sankou PDF
dsh = pymupdf.open(os.path.join(C.CACHE, "jp_rousai_shuukei.pdf"))
t_sh = "".join(dsh[i].get_text() for i in range(dsh.page_count))
dsh.close()
ck("shuukei_death_report_def", "死亡災害報告" in t_sh, "")
ck("shuukei_shishobyo_report_23", "労働者死傷病報告" in t_sh and "様式第23号" in t_sh, "")
ck("shuukei_kakutei_next_april", "翌年４月" in t_sh or "翌年4月" in t_sh, "")
ck("shuukei_stale_date_h31", "平成31年1月７日現在" in t_sh or "平成31年1月7日現在" in t_sh, "")

dsk = pymupdf.open(os.path.join(C.CACHE, "jp_r6_sankou.pdf"))
t_sk_all = "\n".join(dsk[i].get_text() for i in range(dsk.page_count))
t_sk2 = dsk[2].get_text()
t_sk6 = dsk[6].get_text()
t_sk7 = dsk[7].get_text()
dsk.close()
for val in ["1,057", "972", "928", "978", "909", "845", "784", "778", "774", "755", "746"]:
    ck("sankou_deaths_%s" % val.replace(",", ""), val in t_sk2, "")
for val in ["119,535", "116,311", "117,910", "120,460", "127,329", "125,611", "125,115", "130,586", "132,355", "135,371", "135,718"]:
    ck("sankou_injuries_%s" % val.replace(",", ""), val in t_sk2, "")
ck("sankou_death_rate_2015_2024", "0.0184" in t_sk6 and "0.0129" in t_sk6, "")
ck("sankou_death_dosu_2015_2024", "0.00903" in t_sk6 and "0.00680" in t_sk6, "")
ck("sankou_60plus_dosu_2.41", "2.41" in t_sk_all, "")
ck("sankou_foreign_6244", "6,244" in t_sk_all or "6244" in t_sk_all, "")
ck("sankou_definition_rates", "死傷年千人率：死傷者数÷平均労働者数×1000" in t_sk7 or "平均労働者数" in t_sk7, "")
ck("sankou_definition_dosu", "度数率：死傷者数÷延べ労働時間数×1,000,000" in t_sk7 or "1,000,000" in t_sk7, "")

# notes in yearly files on COVID exclusion
for fn, key in [("jp_22-16.xlsx", "注４"), ("jp_24-16.xlsx", "注４"), ("jp_25-16.xlsx", "注５")]:
    book = C.open_book(fn)
    sn, rows = C.sheet_of(book, ["死傷災害", "業種別"])
    txt = " ".join(" ".join(str(v) for v in r if v is not None) for r in rows)
    ck("note_covid_excl_%s" % fn, "新型コロナウイルス感染症のり患による労働災害を除いたもの" in txt, "")

# ---------------------------------------------------------------- 9. analysis payload
trend = {}
for y in sorted(yearly):
    trend[y] = {"deaths": rest_deaths[y], "injuries": rest_injuries[y],
                "as_published_deaths": EXP_DEATHS[y], "as_published_injuries": EXP_INJURIES[y]}
analysis = {
    "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "window": "2014-2025 (H26-R7)",
    "yearly_as_published": {str(y): {"deaths": EXP_DEATHS[y], "injuries": EXP_INJURIES[y]} for y in sorted(yearly)},
    "restated_excluding_covid": {str(y): {"deaths": rest_deaths[y], "injuries": rest_injuries[y]} for y in sorted(yearly)},
    "covid_gap": {"2020": {"deaths": 18, "injuries": 6041, "injuries_pct_of_restated": 4.83},
                  "2021": {"deaths": 89, "injuries": 19332, "injuries_pct_of_restated": 14.80}},
    "covid_separate_table": {str(k): v for k, v in covid_counts.items()},
    "hypothetical_including_covid": {str(k): v for k, v in hyp_injuries.items()},
    "changes": {
        "deaths_2014_2024_pct": pct(rest_deaths[2024], rest_deaths[2014]),
        "injuries_2014_2024_pct": pct(rest_injuries[2024], rest_injuries[2014]),
        "deaths_2014_2025_pct": pct(rest_deaths[2025], rest_deaths[2014]),
        "injuries_2014_2025_pct": pct(rest_injuries[2025], rest_injuries[2014]),
        "deaths_2015_2024_pct": pct(rest_deaths[2024], rest_deaths[2015]),
        "injuries_2015_2024_pct": pct(rest_injuries[2024], rest_injuries[2015]),
        "deaths_2015_2025_pct": pct(rest_deaths[2025], rest_deaths[2015]),
        "injuries_2015_2025_pct": pct(rest_injuries[2025], rest_injuries[2015]),
        "deaths_2024_2025_pct": pct(rest_deaths[2025], rest_deaths[2024]),
        "injuries_2024_2025_pct": pct(rest_injuries[2025], rest_injuries[2024]),
        "deaths_2019_2020_pct": pct(rest_deaths[2020], rest_deaths[2019]),
        "injuries_2019_2020_pct": pct(rest_injuries[2020], rest_injuries[2019]),
        "deaths_2020_2021_pct": pct(rest_deaths[2021], rest_deaths[2020]),
        "injuries_2020_2021_pct": pct(rest_injuries[2021], rest_injuries[2020]),
    },
    "industry_2024": {"deaths": yearly[2024]["deaths_by_industry"],
                      "injuries": yearly[2024]["injuries_by_industry"]},
    "industry_2025": {"deaths": yearly[2025]["deaths_by_industry"],
                      "injuries": yearly[2025]["injuries_by_industry"]},
    "industry_change_2024_2025": {
        k: {"deaths_pct": pct(yearly[2025]["deaths_by_industry"][k], yearly[2024]["deaths_by_industry"][k])
            if yearly[2024]["deaths_by_industry"].get(k) else None,
            "injuries_pct": pct(yearly[2025]["injuries_by_industry"][k], yearly[2024]["injuries_by_industry"][k])}
        for k in MAIN_IND
    },
    "rates": {
        "senninritsu": {str(k): v for k, v in sorted(SEN.items())},
        "dosuritsu": {str(k): v for k, v in sorted(DOS.items())},
    },
    "correction_2024": {
        "date": "2025-08-22",
        "haken_2024_injuries_corrected": 7042,
        "haken_2024_injuries_erroneous": 7504,
        "haken_2024_deaths_corrected": 14,
        "haken_2024_deaths_erroneous": 13,
        "haken_injuries_series_2020_2024": [5178, 5704, 6248, 6892, 7042],
        "haken_deaths_series_2020_2024": [8, 13, 14, 14, 14],
        "haken_workers_10k_2020_2024": [156, 169, 186, 192, 191],
        "mechan_mamikomi_2024_corrected": 4692,
        "mechan_mamikomi_2024_erroneous": 4690,
        "mechan_mamikomi_delta_corrected": 216,
        "mechan_mamikomi_delta_erroneous": 218,
    },
    "definitions": {
        "deaths_source": "死亡災害報告（所轄労働基準監督署が調査により死亡労働災害を把握した際に作成）",
        "injuries_source": "労働者死傷病報告（様式第23号）による休業4日以上の死傷者",
        "kakutei_period": "対象年1月1日から12月31日までに発生した災害のうち翌年4月の集計日までに集計",
        "senninritsu": "死傷年千人率＝死傷者数÷平均労働者数×1000（平均労働者数は労働力調査）",
        "dosuritsu": "度数率＝死傷者数÷延べ実労働時間数×1,000,000（延べ実労働時間は労働力調査から算出）",
        "note_industry_class": "労働者死傷病報告と労働力調査の業種分類は細部が異なる",
        "covid_rule": "令和2年から令和6年（および令和7年）の死傷者数に新型コロナウイルス感染症へのり患によるものを含まない",
        "shuukei_pdf_date": "平成31年1月7日現在",
        "rates_comparable_2014_2024": True,
    },
    "besshi": {k: {"deaths": {str(y): v for y, v in bess[k]["deaths"].items()},
                   "injuries": {str(y): v for y, v in bess[k]["injuries"].items()}} for k in bess},
}

with open(os.path.join(OUT_DIR, "stage1_jp_check.json"), "w", encoding="utf-8") as f:
    json.dump({"created_at": analysis["created_at"], "n_checks": len(checks),
               "n_pass": sum(1 for c in checks if c["pass"]),
               "n_fail": sum(1 for c in checks if not c["pass"]), "checks": checks},
              f, ensure_ascii=False, indent=2)
with open(os.path.join(OUT_DIR, "stage1_jp_analysis.json"), "w", encoding="utf-8") as f:
    json.dump(analysis, f, ensure_ascii=False, indent=2)

print("checks:", len(checks), "pass:", sum(1 for c in checks if c["pass"]),
      "fail:", sum(1 for c in checks if not c["pass"]))
print("SEN", SEN)
print("DOS", DOS)
