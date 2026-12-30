# -*- coding: utf-8 -*-
"""Formal novelty search record for round-028 candidate 1 (Japan MHLW work-accident measurement audit).

Transcribes the actual paper_search / paper_get tool responses called on 2026-12-30 in this session.
Queries and returned records are recorded verbatim (titles, ids, years, venues, URLs); the one
failed query (Japanese characters in the query string) is kept as an error record.
"""
import json, os, datetime

OUT_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "阶段1-B-日本劳动灾害统计测量审计"))

queries = [
    {"q": "Japan work accident statistics 労働災害発生状況 measurement audit official statistics",
     "tool": "paper_search", "status": "error",
     "error": "Cannot read properties of undefined (reading 'toLowerCase')",
     "note": "query containing Japanese characters rejected at the tool layer; retried in English as Q1"},
    {"q": "Japan occupational injury official statistics surveillance audit COVID-19",
     "tool": "paper_search", "status": "ok", "n": 10,
     "sources": "arXiv, OpenAlex, Crossref, Europe PMC; Semantic Scholar rate limited (Not answered)",
     "top": [
         {"id": "10.3233/sji-2023-39-2-s01", "title": "The Impact of COVID-19 on Official Statistics", "year": 2023,
          "venue": "Statistical Journal of the IAOS", "via": "Crossref"},
         {"id": "10.3233/sji-2020-36-4-s01", "title": "The Impact of the COVID-19 Pandemic on Official Statistics",
          "year": 2020, "venue": "Statistical Journal of the IAOS", "via": "Crossref"},
         {"id": "10.1016/0376-6349(90)90111-8",
          "title": "The use of hospital based injury surveillance systems in determining missing reports on the official occupational accident registers",
          "year": 1990, "venue": "Journal of Occupational Accidents", "via": "Crossref"},
         {"id": "arXiv:2004.10100",
          "title": "Syndromic surveillance using search query logs and user location information from smartphones against COVID-19 clusters in Japan",
          "year": 2020, "venue": "arXiv", "via": "arXiv"},
     ],
     "verdict": "no measurement-audit paper on the Japanese MHLW work-accident series identified"},
    {"q": "occupational injuries Japan official statistics trend analysis workers compensation",
     "tool": "paper_search", "status": "ok", "n": 12,
     "sources": "arXiv, OpenAlex, Crossref, Europe PMC; Semantic Scholar rate limited",
     "top": [
         {"id": "10.1093/joccuh/uiag038", "title": "Comparison of workers' compensation systems in Singapore and Japan",
          "year": 2026, "venue": "Journal of Occupational Health", "via": "OpenAlex, Europe PMC"},
         {"id": "10.1016/j.shaw.2026.07.005",
          "title": "Occupational Morbidity and Fatal Injuries in Thailand, 2007-2024: A Nationwide Time-trend Study Using Workers' Compensation Records",
          "year": 2026, "venue": "Safety and Health at Work", "via": "OpenAlex, Crossref"},
         {"id": "10.1002/ajim.23448",
          "title": "Epidemiology of occupational injuries in construction workers between 2009 and 2018 in South Korea",
          "year": 2022, "venue": "American Journal of Industrial Medicine", "via": "OpenAlex, Europe PMC"},
         {"id": "10.1539/eohp.2025-0051",
          "title": "A comparative review of health care and occupational health systems across selected Asian countries",
          "year": 2026, "venue": "Environmental and occupational health practice", "via": "Europe PMC"},
     ],
     "verdict": "closest analogues are national time-trend analyses of WC records (Thailand, Korea construction); none audits the Japanese official series"},
    {"q": "dispatched temporary workers occupational injuries Japan trend",
     "tool": "paper_search", "status": "ok", "n": 10,
     "sources": "arXiv, OpenAlex, Crossref, Europe PMC; Semantic Scholar rate limited",
     "top": [
         {"id": "10.1093/joccuh/uiag038", "title": "Comparison of workers' compensation systems in Singapore and Japan",
          "year": 2026, "venue": "Journal of Occupational Health", "via": "OpenAlex, Europe PMC"},
         {"id": "W2885107946",
          "title": "Dispatch Workers as an Irreversible Trend: A Critical Discourse Analysis of the Representation of Dispatch Workers in Editorials of two Japanese Newspapers",
          "year": 2018, "venue": "DiVA (Stockholm University)", "via": "OpenAlex"},
         {"id": "10.5363/tits.18.5_14",
          "title": "Challenges and Perspective of Non-regular Workers - Part-time, temporary, dispatched workers - in Japan",
          "year": 2013, "venue": "TRENDS IN THE SCIENCES", "via": "Crossref"},
     ],
     "verdict": "no quantitative audit of the MHLW dispatched-worker series (incl. the 2024-08-22 correction) found"},
    {"q": "self-rated health occupational injury Japan prospective cohort workers",
     "tool": "paper_search", "status": "ok", "n": 10,
     "sources": "arXiv, OpenAlex, Crossref, PubMed, Europe PMC; Semantic Scholar rate limited",
     "top": [
         {"id": "10.1093/joccuh/uiaf054",
          "title": "The relationship between self-rated health and occupational accidents: a nationwide prospective cohort study",
          "year": 2025, "venue": "Journal of Occupational Health", "via": "OpenAlex, Crossref, PubMed"},
         {"id": "10.2486/indhealth.43.89",
          "title": "Sleep-related Risk of Occupational Injuries in Japanese Small and Medium-scale Enterprises",
          "year": 2005, "venue": "Industrial Health", "via": "OpenAlex"},
     ],
     "verdict": "individual-level risk-factor studies only; no official-series measurement audit"},
]

paper_get = [
    {"id": "10.1093/joccuh/uiaf054",
     "title": "The relationship between self-rated health and occupational accidents: a nationwide prospective cohort study",
     "authors": "Yuto Fukui, Tomohisa Nagata, Kiminori Odagami, Koji Mori, on behalf of the W S-Ohpm study",
     "date": "2025-01-01", "venue": "Journal of Occupational Health", "type": "article",
     "doi": "10.1093/joccuh/uiaf054", "pmid": "41082939", "pmcid": "12617413", "cited_by": 1,
     "found_in": "OpenAlex, Crossref, Europe PMC", "retrieved": "abstract via paper_get",
     "scope": "15,744-participant prospective cohort, self-rated health vs self-reported occupational accidents; not an official-statistics audit"},
    {"id": "10.1016/j.shaw.2026.07.005",
     "title": "Occupational Morbidity and Fatal Injuries in Thailand, 2007-2024: A Nationwide Time-trend Study Using Workers' Compensation Records",
     "authors": "Pirawan Wangupadcha, Wor Mi Thi, Thodsaphon Lunnoo, Ratanee Kammoolkon, Birabongse Hardthakwong",
     "date": "2026-07-28", "venue": "Safety and Health at Work", "type": "article",
     "doi": "10.1016/j.shaw.2026.07.005", "pmid": "42857261", "pmcid": "13650350", "cited_by": 0,
     "found_in": "OpenAlex, Crossref, Europe PMC", "retrieved": "abstract via paper_get",
     "scope": "Thailand Social Security Office administrative records 2007-2024; injury rate 24.57 to 7.29 per 1,000 workers; no measurement audit of definitional breaks"},
    {"id": "10.1093/joccuh/uiag038",
     "title": "Comparison of workers' compensation systems in Singapore and Japan",
     "authors": "Kee Leng Chua, Alvin Kian Wei Tan, Kimiyo Mori, Chikage Nagano, Seichi Horie, David Soo Quee Koh",
     "date": "2026-01-01", "venue": "Journal of Occupational Health", "type": "article",
     "doi": "10.1093/joccuh/uiag038", "pmid": "42436617", "pmcid": "13464671", "cited_by": 1,
     "found_in": "OpenAlex, Europe PMC", "retrieved": "abstract via paper_get",
     "scope": "narrative review of two workers' compensation systems; notes underreporting as a shared challenge"},
    {"id": "10.1016/0376-6349(90)90111-8",
     "title": "The use of hospital based injury surveillance systems in determining missing reports on the official occupational accident registers",
     "authors": "Oydis Ueland", "date": "1990-06-01", "venue": "Journal of Occupational Accidents", "type": "other",
     "doi": "10.1016/0376-6349(90)90111-8", "cited_by": 0, "found_in": "OpenAlex, Crossref",
     "retrieved": "metadata only (no abstract in indexes)"},
    {"id": "10.1002/ajim.23448",
     "title": "Epidemiology of occupational injuries in construction workers between 2009 and 2018 in South Korea",
     "authors": "Saemi Jung, Tae-Kyoung Kim, Yoon-Ji Kim, Young-Ki Kim, Dongmug Kang, Se-Yeong Kim",
     "date": "2022-11-25", "venue": "American Journal of Industrial Medicine", "type": "article",
     "doi": "10.1002/ajim.23448", "pmid": "36433706", "pmcid": "10100143", "cited_by": 26,
     "found_in": "OpenAlex, Crossref, Europe PMC", "retrieved": "abstract via paper_get",
     "scope": "158,947 accepted claims 2009-2018; incidence 700.36 to 1,195.98 per 100,000"},
    {"id": "10.2486/indhealth.2017-0218",
     "title": "Risk factors for occupational accidents in agricultural enterprises in Japan",
     "authors": "Goh Ichihara, Takehisa Matsukawa, Fumihiko Kitamura, Kazuhito Yokoyama",
     "date": "2019-09-26", "venue": "Industrial Health", "type": "article",
     "doi": "10.2486/indhealth.2017-0218", "pmid": "30760651", "pmcid": "6783292", "cited_by": 20,
     "found_in": "OpenAlex, Europe PMC", "retrieved": "abstract via paper_get",
     "scope": "cross-sectional questionnaire of 1,606 agricultural employees in Japan; not an official-series audit"},
]

out = {
    "searched_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "tool": "paper_search / paper_get (AI4Scholar)",
    "queries": queries,
    "paper_get_verified": paper_get,
    "not_searched": ["Semantic Scholar (rate limited)", "CNKI", "Google Scholar", "Scopus", "Web of Science", "Embase"],
    "full_text_read": False,
    "conclusion": (
        "Across 4 successful English queries (OpenAlex, Crossref, PubMed, Europe PMC, arXiv) and 6 paper_get "
        "metadata checks, no peer-reviewed paper was found that audits the MHLW 労働災害発生状況 annual series "
        "(2014-2025), the COVID-19 inclusion/exclusion step, or the 2024-08-22 correction. The closest works are "
        "national WC-record trend studies (Thailand 2026; South Korea construction 2022), system comparisons "
        "(Singapore-Japan 2026), hospital-surveillance underreporting (Ueland 1990) and individual-level Japanese "
        "risk-factor studies (Fukui 2025; Ichihara 2019; Nakata 2005). Fast scan does not replace a full systematic "
        "search; stage 2 must re-check before submission."
    ),
}
with open(os.path.join(OUT_DIR, "stage1_jp_lit_search.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("saved stage1_jp_lit_search.json; queries:", len(queries), "paper_get:", len(paper_get))
