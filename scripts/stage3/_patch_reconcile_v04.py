# -*- coding: utf-8 -*-
from pathlib import Path

src = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round028_japan\stage3\reconcile_stage3_v03_numbers_jp.py")
dst = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round028_japan\stage3\reconcile_stage3_v04_numbers_jp.py")
s = src.read_text(encoding="utf-8")
repl = [
    ('"""Full number reconciliation for stage 3 v0.3 (Japan MHLW measurement audit).',
     '"""Full number reconciliation for stage 3 v0.4 (Japan MHLW measurement audit).'),
    ('in Manuscript_draft_v0.3.md, checks the markdown tables cell by cell, checks',
     'in Manuscript_draft_v0.4.md, checks the markdown tables cell by cell, checks'),
    ('Writes stage3_v03_numbers_reconciliation.json and', 'Writes stage3_v04_numbers_reconciliation.json and'),
    ('Numbers_traceability_stage3_v03_Japan.md. Exit non-zero on any failure.', 'Numbers_traceability_stage3_v04_Japan.md. Exit non-zero on any failure.'),
    ('ms = read_text(S3 / "Manuscript_draft_v0.3.md")', 'ms = read_text(S3 / "Manuscript_draft_v0.4.md")'),
    ('strobe = read_text(S3 / "STROBE_checklist_en_v3_Japan.md")', 'strobe = read_text(S3 / "STROBE_checklist_en_v4_Japan.md")'),
    ('tp = read_text(S3 / "Title_Page_AJIM_v0.3.md")', 'tp = read_text(S3 / "Title_Page_AJIM_v0.4.md")'),
    ('    check("C15", f"all {len(tokens)} manuscript number tokens present", not missing, missing[:10])',
     '    check("C15", f"all {len(tokens)} manuscript number tokens present", not missing, missing[:10])'),
    ('              "2.2773", "2.3481", "1.1170", "1.2371", "4.37%", "4.66%", "9.94", "3.03%", "0.903", "0.745", "0.0003", "0.0133",',
     '              "2.2773", "2.3481", "1.1170", "1.2371", "4.37%", "4.66%", "9.93", "3.03%", "0.903", "0.745", "0.0003", "0.0133",'),
    ('    check("B25", "2021 published injuries +14.31% and overstatement 9.94pp", near((149918 / 131156 - 1) * 100, 14.31, 0.01) and near((149918 / 131156 - 1) * 100 - 4.37, 9.94, 0.01))',
     '    check("B25", "2021 published injuries +14.31% and overstatement 9.93pp", near((149918 / 131156 - 1) * 100, 14.31, 0.01) and near((149918 / 131156 - 1) * 100 - 4.37, 9.93, 0.005))'),
    ('    check("C18", "body word counts 4,144 and 4,238 recorded", body_wo == 4144 and body_in == 4238, f"{body_wo},{body_in}")',
     '    check("C18", "body word counts 4,230 and 4,324 recorded", body_wo == 4230 and body_in == 4324, f"{body_wo},{body_in}")'),
    ('    check("D04", "STROBE references manuscript hash", "59f6c7156496537a" in strobe and "263 lines" in strobe)',
     '    check("D04", "STROBE references manuscript hash", "919c355c2a466dea" in strobe and "263 lines" in strobe and "Structured abstract of 249 words" in strobe)'),
    ('    check("D14", "title page metrics match manuscript", "249 words" in tp and "16 references" in tp and "4 tables" in tp and "2 figures" in tp and "4,144 words" in tp)',
     '    check("D14", "title page metrics match manuscript", "249 words" in tp and "16 references" in tp and "4 tables" in tp and "2 figures" in tp and "4,230 words" in tp)'),
    ('    check("G04", "rounding sensitivity numbers present", all(t in ms for t in ["0.00005", "0.28-0.30 percentage points", "0.27-0.28 percentage points", "3.03-3.04%", "-3.33% to -3.32%", "-0.005% to +0.004%", "0.28 percentage points in the logarithmic decomposition"]))',
     '    check("G04", "rounding sensitivity numbers present", all(t in ms for t in ["0.00005", "0.28-0.30", "0.26-0.29", "3.02-3.04%", "-3.34% to -3.32%", "-0.005% to +0.004%", "0.28 percentage points in the logarithmic decomposition"]))'),
    ('    check("D15", "STROBE rows 14a, 14b, 15 cite Figures 1-2", "Figures 1-2" in strobe and "Figure legends (lines 253-263)" in strobe)',
     '    check("D15", "STROBE rows 14a, 14b, 15 cite Figures 1-2", "Figures 1-2" in strobe and "Figure legends (lines 253-263)" in strobe)'),
    ('        "manuscript": {"path": str(S3 / "Manuscript_draft_v0.3.md"), "bytes": (S3 / "Manuscript_draft_v0.3.md").stat().st_size, "sha256": hashlib.sha256((S3 / "Manuscript_draft_v0.3.md").read_bytes()).hexdigest()},',
     '        "manuscript": {"path": str(S3 / "Manuscript_draft_v0.4.md"), "bytes": (S3 / "Manuscript_draft_v0.4.md").stat().st_size, "sha256": hashlib.sha256((S3 / "Manuscript_draft_v0.4.md").read_bytes()).hexdigest()},'),
    ('    jp = S3 / "stage3_v03_numbers_reconciliation.json"', '    jp = S3 / "stage3_v04_numbers_reconciliation.json"'),
    ('    lines = ["# Numbers traceability: stage 3 v0.3 (Japan MHLW work accident statistics measurement audit)", "",',
     '    lines = ["# Numbers traceability: stage 3 v0.4 (Japan MHLW work accident statistics measurement audit)", "",'),
    ('             f"> Date: 2026-12-30. Manuscript: Manuscript_draft_v0.3.md. Script: `_src/round028_japan/stage3/reconcile_stage3_v03_numbers_jp.py`. Checks: {len(CHECKS)}, failed: {len(fails)}.", "",',
     '             f"> Date: 2026-12-30. Manuscript: Manuscript_draft_v0.4.md. Script: `_src/round028_japan/stage3/reconcile_stage3_v04_numbers_jp.py`. Checks: {len(CHECKS)}, failed: {len(fails)}.", "",'),
    ('("G", "G. Gate B v1 adjudicated revisions")]:', '("G", "G. Gate B v1 adjudicated revisions"), ("H", "H. Gate B v2 revisions")]:'),
    ('    md = S3 / "Numbers_traceability_stage3_v03_Japan.md"', '    md = S3 / "Numbers_traceability_stage3_v04_Japan.md"'),
]
for a, b in repl:
    assert s.count(a) == 1, (s.count(a), a[:90])
    s = s.replace(a, b)

h = '''
    # ---------------- H. Gate B v2 revisions ----------------
    check("H01", "exact 9.93 pp replaces 9.94", ms.count("9.94") == 0 and ms.count("9.93") == 2)
    check("H02", "comma splice fixed", "in 2021). This is consistent with sector-by-sector" in ms and "in 2021), This is" not in ms)
    check("H03", "rounding design documented", "one printed rate at a time" in ms and "jointly" in ms and "all four rates of the two-year comparison" in ms)
    check("H04", "joint bounds present", all(t in ms for t in ["0.28-0.30", "0.26-0.29", "3.02-3.04%", "-3.34% to -3.32%", "-0.29% to -0.27%"]))
    check("H05", "ILOSTAT propagation tempered", "would be expected to propagate" in ms and "propagates to those data" not in ms)
    check("H06", "2020 denominator wording fixed", "in 2020 the dosuritsu rose 3.03% while injuries fell 0.39% and implied hours fell 3.33%" in ms)
    check("H07", "abstract healthcare window and 249 words", "76.20% (2015-2024), accounting for 42.04%" in ms and abs_words == 249)
    check("H08", "rate table qualifier fixed", ms.count("No rate table for 2025 was published in the frozen files.") == 2)
    check("H09", "rule label and after-2015 qualifier", "eight reading and reporting rules" in ms and "after 2015 was available" in ms and "after 2016" not in ms)
    check("H10", "prior-year comparison column clarified", "prior-year comparison column of the 2023 workbook, which prints 2022 alongside 2023" in ms)
    check("H11", "separate-table sentence and industries wording", "cannot be treated as part of the same case series" in ms and "industries other than healthcare and sanitation" in ms)
    check("H12", "panel A note clarifies four changes and two unchanged totals", "Panel A shows the four substantive numeric changes and the two unchanged headline totals" in ms)
'''
anchor = '    # ---------------- write outputs ----------------'
assert s.count(anchor) == 1
s = s.replace(anchor, h + "\n" + anchor)
dst.write_text(s, encoding="utf-8")
print("patched", dst)
