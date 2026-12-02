"""Export every country's built composition for outside review.

    python3 scripts/export_compositions.py      # docs/compositions.csv

One row per (country, group) with people >= 100: country, how its data were made (tier and
source), the group's name and where it sits in the legend, people and share of the country.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pipeline.paths import DATA, STATS  # noqa: E402
from pipeline.taxonomy import load_groups, macro_groups  # noqa: E402

METHOD = {"1": "census, small areas", "2": "census, districts", "2a": "census tables, districts", "2b": "survey (DHS), districts",
          "3": "proxy (language/citizenship/birthplace)", "4": "model: homeland map fitted to national figures"}


def main() -> None:
    raw, tax = load_groups()
    by = {n["id"]: n for n in raw}
    macros, macro_of = macro_groups(raw)
    mname = {m["id"]: m["name"] for m in macros}
    countries = json.loads((DATA / "web" / "countries.json").read_text())
    out = ROOT / "docs" / "compositions.csv"
    rows = 0
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["iso3", "country", "method", "source", "top_level_group", "family", "group_id", "group", "people", "share_pct"])
        for p in sorted(STATS.glob("*.json")):
            st = json.loads(p.read_text())
            iso = st["iso3"]
            c = countries.get(iso, {})
            tot = sum(st["people"].values()) or 1
            small = sum(v for v in st["people"].values() if v < 100)
            if small > 0:
                w.writerow([iso, c.get("name", iso), METHOD.get(str(c.get("tier", "")), c.get("tier", "")), c.get("title", ""),
                            "", "", "", "Groups under 100 people each (combined)", round(small), round(100 * small / tot, 3)])
                rows += 1
            for g, v in sorted(st["people"].items(), key=lambda x: -x[1]):
                if v < 100:
                    continue
                n = by.get(g, {"name": g})
                l1 = tax.l1_of(g) if g in by else ""
                w.writerow([iso, c.get("name", iso), METHOD.get(str(c.get("tier", "")), c.get("tier", "")), c.get("title", ""),
                            mname.get(macro_of.get(g, ""), ""), by.get(l1, {}).get("name", ""), g, n["name"], round(v), round(100 * v / tot, 3)])
                rows += 1
    print(rows, "rows ->", out)


if __name__ == "__main__":
    main()
