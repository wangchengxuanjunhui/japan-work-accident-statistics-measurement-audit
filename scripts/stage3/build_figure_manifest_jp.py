# -*- coding: utf-8 -*-
"""Build figure_sources.json for the round-028 Japan stage 3 figures."""
from __future__ import annotations

import csv
import datetime
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S2 = BASE / "阶段2-B-日本劳动灾害统计测量审计"
S3 = BASE / "阶段3-B-日本劳动灾害统计测量审计"
FIG = S3 / "figures"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def meta(p: Path) -> dict:
    im = Image.open(p)
    return {
        "file": p.name,
        "bytes": p.stat().st_size,
        "sha256": sha(p),
        "width_px": im.width,
        "height_px": im.height,
        "dpi": [round(float(x), 4) for x in im.info.get("dpi", (0, 0))],
        "mode": im.mode,
    }


def rows(p: Path) -> list[dict[str, str]]:
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


panel_files = [
    "jp_main_panel_2014_2025.csv",
    "jp_rates_panel_2014_2024.csv",
    "jp_covid_and_hypothetical_panel.csv",
    "jp_haken_correction_panel_2020_2024.csv",
    "jp_external_ilostat_panel.csv",
    "jp_industry_panel_2015_2025.csv",
]

figures = {
    "Figure1": {
        "stem": "Figure1_Japan_series_covid_correction",
        "source_csv": "Figure1_source.csv",
        "source_panels": [
            "jp_main_panel_2014_2025.csv",
            "jp_covid_and_hypothetical_panel.csv",
            "jp_haken_correction_panel_2020_2024.csv",
            "jp_external_ilostat_panel.csv",
            "stage2_jp_results.json",
        ],
        "panels": "A deaths and injuries 2014-2025 restated vs as published in 2020-2021, B separate COVID-19 injury tables and hypothetical old-definition totals 2022-2025, C 22 August 2025 correction and dispatched-worker series 2020-2024, D overlap of the two headline series against ILOSTAT Japan 2014-2015",
    },
    "Figure2": {
        "stem": "Figure2_Japan_rates_denominators_industry",
        "source_csv": "Figure2_source.csv",
        "source_panels": [
            "jp_rates_panel_2014_2024.csv",
            "jp_industry_panel_2015_2025.csv",
            "jp_main_panel_2014_2025.csv",
            "stage2_jp_results.json",
        ],
        "panels": "A published senninritsu and dosuritsu 2014-2024, B restated injuries and implied denominators index 2014=100, C year-on-year changes in injuries and the two rates 2015-2024, D healthcare and sanitation injuries and their share 2015-2025",
    },
}

out = {
    "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "dpi": 600,
    "script": str(HERE.relative_to(BASE) / "make_figures_jp.py").replace("\\", "/"),
    "generated_script_sha256": sha(HERE / "make_figures_jp.py"),
    "captions_file": "figure_captions.md",
    "captions_bytes": (FIG / "figure_captions.md").stat().st_size,
    "captions_sha256": sha(FIG / "figure_captions.md"),
    "source_panels": {},
    "figures": {},
}

for name in panel_files:
    out["source_panels"][name] = {"bytes": (S2 / name).stat().st_size, "sha256": sha(S2 / name)}
out["source_panels"]["stage2_jp_results.json"] = {
    "bytes": (S2 / "stage2_jp_results.json").stat().st_size,
    "sha256": sha(S2 / "stage2_jp_results.json"),
}

for label, spec in figures.items():
    stem = spec["stem"]
    src = FIG / spec["source_csv"]
    entry = {
        "png": meta(FIG / f"{stem}.png"),
        "tif": meta(FIG / f"{stem}.tif"),
        "source_csv": src.name,
        "source_csv_bytes": src.stat().st_size,
        "source_csv_sha256": sha(src),
        "source_csv_rows": len(rows(src)),
        "source_panels": spec["source_panels"],
        "panels": spec["panels"],
    }
    out["figures"][label] = entry

(FIG / "figure_sources.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
print("wrote", FIG / "figure_sources.json")
for label, spec in figures.items():
    src = FIG / spec["source_csv"]
    print(label, "rows", len(rows(src)))
