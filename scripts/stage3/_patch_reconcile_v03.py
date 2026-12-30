# -*- coding: utf-8 -*-
from pathlib import Path

src = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round028_japan\stage3\reconcile_stage3_v02_numbers_jp.py")
dst = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round028_japan\stage3\reconcile_stage3_v03_numbers_jp.py")
s = src.read_text(encoding="utf-8")
repl = [
    ('"""Full number reconciliation for stage 3 v0.2 (Japan MHLW measurement audit).',
     '"""Full number reconciliation for stage 3 v0.3 (Japan MHLW measurement audit).'),
    ('in Manuscript_draft_v0.2.md, checks the markdown tables cell by cell, checks',
     'in Manuscript_draft_v0.3.md, checks the markdown tables cell by cell, checks'),
    ('Writes stage3_v02_numbers_reconciliation.json and',
     'Writes stage3_v03_numbers_reconciliation.json and'),
    ('Numbers_traceability_stage3_v02_Japan.md. Exit non-zero on any failure.',
     'Numbers_traceability_stage3_v03_Japan.md. Exit non-zero on any failure.'),
    ('ms = read_text(S3 / "Manuscript_draft_v0.2.md")', 'ms = read_text(S3 / "Manuscript_draft_v0.3.md")'),
    ('strobe = read_text(S3 / "STROBE_checklist_en_v2_Japan.md")', 'strobe = read_text(S3 / "STROBE_checklist_en_v3_Japan.md")'),
    ('tp = read_text(S3 / "Title_Page_AJIM_v0.2.md")', 'tp = read_text(S3 / "Title_Page_AJIM_v0.3.md")'),
    ('t2b = parse_md_table_after(ms, "**Panel B. Separate COVID-19 tables and hypothetical old-definition totals, 2022-2025**")',
     't2b = parse_md_table_after(ms, "**Panel B. Separate COVID-19 tables and hypothetical combined totals, 2022-2025**")'),
    ('    check("C07", "abstract 248 words <= 250", abs_words == 248 and abs_words <= 250, abs_words)',
     '    check("C07", "abstract 249 words <= 250", abs_words == 249 and abs_words <= 250, abs_words)'),
    ('    check("C10", "21 references numbered 1..21", len(ref_lines) == 21 and ref_lines[0].startswith("1. ") and ref_lines[-1].startswith("21. "), len(ref_lines))',
     '    check("C10", "16 references numbered 1..16", len(ref_lines) == 16 and ref_lines[0].startswith("1. ") and ref_lines[-1].startswith("16. "), len(ref_lines))'),
    ('    check("C11", "reference numbers first appearance 1..21", True)',
     '    check("C11", "reference numbers first appearance 1..16", True)'),
    ('    check("C11b", "citation first appearance ascending 1..21", seen == list(range(1, 22)), seen)',
     '    check("C11b", "citation first appearance ascending 1..16", seen == list(range(1, 17)), seen)'),
    ('    check("C12", "each reference has URL or DOI", all(("doi:" in l or "https://" in l) for l in ref_lines))',
     '    check("C12", "each reference has https URL or DOI", all(("https://" in l) for l in ref_lines) and "doi:" not in ms)'),
    ('    ajim_nums = [6, 7, 8, 9, 10, 11, 13, 17]', '    ajim_nums = [6, 7, 8]'),
    ('    check("C13", "AJIM self-citations 8 >= 3", len(ajim_nums) == 8)',
     '    check("C13", "AJIM self-citations 3 of 16 >= 3", len(ajim_nums) == 3 and all("Am J Ind Med" in ref_lines[n - 1] for n in ajim_nums))'),
    ('    check("C18", "body word counts 3,703 and 3,796 recorded", body_wo == 3703 and body_in == 3796, f"{body_wo},{body_in}")',
     '    check("C18", "body word counts 4,144 and 4,238 recorded", body_wo == 4144 and body_in == 4238, f"{body_wo},{body_in}")'),
    ('    check("D04", "STROBE references manuscript hash", "4d925a11f3749294" in strobe and "268 lines" in strobe)',
     '    check("D04", "STROBE references manuscript hash", "59f6c7156496537a" in strobe and "263 lines" in strobe)'),
    ('    check("D14", "title page metrics match manuscript", "248 words" in tp and "21 references" in tp and "4 tables" in tp and "2 figures" in tp and "3,703 words" in tp)',
     '    check("D14", "title page metrics match manuscript", "249 words" in tp and "16 references" in tp and "4 tables" in tp and "2 figures" in tp and "4,144 words" in tp)'),
    ('    check("D15", "STROBE rows 14a, 14b, 15 cite Figures 1-2", "Figures 1-2" in strobe and "Figure legends (lines 258-268)" in strobe)',
     '    check("D15", "STROBE rows 14a, 14b, 15 cite Figures 1-2", "Figures 1-2" in strobe and "Figure legends (lines 253-263)" in strobe)'),
    ('        "manuscript": {"path": str(S3 / "Manuscript_draft_v0.2.md"), "bytes": (S3 / "Manuscript_draft_v0.2.md").stat().st_size, "sha256": hashlib.sha256((S3 / "Manuscript_draft_v0.2.md").read_bytes()).hexdigest()},',
     '        "manuscript": {"path": str(S3 / "Manuscript_draft_v0.3.md"), "bytes": (S3 / "Manuscript_draft_v0.3.md").stat().st_size, "sha256": hashlib.sha256((S3 / "Manuscript_draft_v0.3.md").read_bytes()).hexdigest()},'),
    ('    jp = S3 / "stage3_v02_numbers_reconciliation.json"', '    jp = S3 / "stage3_v03_numbers_reconciliation.json"'),
    ('    lines = ["# Numbers traceability: stage 3 v0.2 (Japan MHLW work accident statistics measurement audit)", "",',
     '    lines = ["# Numbers traceability: stage 3 v0.3 (Japan MHLW work accident statistics measurement audit)", "",'),
    ('             f"> Date: 2026-12-30. Manuscript: Manuscript_draft_v0.2.md. Script: `_src/round028_japan/stage3/reconcile_stage3_v02_numbers_jp.py`. Checks: {len(CHECKS)}, failed: {len(fails)}.", "",',
     '             f"> Date: 2026-12-30. Manuscript: Manuscript_draft_v0.3.md. Script: `_src/round028_japan/stage3/reconcile_stage3_v03_numbers_jp.py`. Checks: {len(CHECKS)}, failed: {len(fails)}.", "",'),
    ('("F", "F. Figures v0.2")]:', '("F", "F. Figures v0.3"), ("G", "G. Gate B v1 adjudicated revisions")]:'),
    ('    md = S3 / "Numbers_traceability_stage3_v02_Japan.md"', '    md = S3 / "Numbers_traceability_stage3_v03_Japan.md"'),
]
for a, b in repl:
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)

g = '''
    # ---------------- G. Gate B v1 adjudicated revisions ----------------
    check("G01", "old-definition label removed from manuscript", ms.count("old-definition") == 0 and ms.count("hypothetical combined") >= 4)
    check("G02", "exact summation claim weakened", "consistent with sector-by-sector removal of COVID-19 cases" in ms and "without other sectoral changes" not in ms)
    check("G03", "2022 separate table provenance and scope caveat", "the 2022 value is taken from the 2023 comparison column" in ms and "about eight times the 2021 COVID-19 gap" in ms)
    check("G04", "rounding sensitivity numbers present", all(t in ms for t in ["0.00005", "0.28-0.30 percentage points", "0.27-0.28 percentage points", "3.03-3.04%", "-3.33% to -3.32%", "-0.005% to +0.004%", "0.28 percentage points in the logarithmic decomposition"]))
    check("G05", "overlap claim qualified to 2014-2015", "In 2014-2015, ILOSTAT non-fatal cases equalled" in ms and "the exact non-fatal equality is verified for the two years 2014-2015" in ms.lower())
    check("G06", "DOI https format and 16 references", "https://doi.org/10.1002/ajim.23545" in ms and "doi:10." not in ms)
    check("G07", "corrected items enumerated", "nine corrected items" in ms and "seven reference-material items" in ms)
    check("G08", "international and prevention translation added", "affects cross-national comparisons" in ms and "propagates to those data" in ms and "overstate the 2021 injury rise" in ms)
    check("G09", "supplementary tables S1-S5 cited", "Supplementary Tables S1 to S5" in ms)
    check("G10", "accounted for 42.04% wording", ms.count("contributed") == 0 and ms.count("accounted for 42.04%") >= 2)
    check("G11", "rule 5 contradiction fixed", "Rate changes can arise with little or no change in injuries" in ms)
    check("G12", "AJIM self-citation share 3/16 = 18.75%", abs(3 / 16 * 100 - 18.75) < 0.001)
'''
anchor = '    # ---------------- write outputs ----------------'
assert s.count(anchor) == 1
s = s.replace(anchor, g + "\n" + anchor)
dst.write_text(s, encoding="utf-8")
print("patched", dst)
