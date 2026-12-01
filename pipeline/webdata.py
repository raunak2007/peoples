"""Small JSON files the web app needs (brief section 8: "everything else is looked up").

data/web/groups.json     taxonomy tree with world people per node
data/web/countries.json  per-country source panel: tier, source, year, basis, problems, top groups
"""
from __future__ import annotations

import json
from collections import defaultdict

import geopandas as gpd
import yaml

from .paths import DATA, RAW, SOURCES, STATS
from .taxonomy import load_groups
from .tile import FULL_ZOOM, THIN
from .build import PEOPLE_PER_DOT

TIER_LABEL = {
    "1": "Tier 1: ethnicity or ancestry counted for small areas.",
    "2": "Tier 2: ethnicity counted for districts; spread onto the population grid.",
    "2a": "Tier 2a: official district tables of ethnicity.",
    "2b": "Tier 2b: district estimates from a census sample.",
    "3": "Tier 3: no ethnic count; a proxy (language, citizenship or birthplace) stands in.",
    "4": "Tier 4: estimated from homeland maps, national shares and the population grid.",
}


def country_names() -> dict[str, str]:
    p = DATA / "tiles" / "basemap" / "countries.geojson"
    g = gpd.read_file(p)
    return dict(zip(g["iso3"], g["name"]))


def build() -> None:
    raw, tax = load_groups()
    colours = yaml.safe_load((SOURCES.parent / "taxonomy" / "colours.yaml").read_text())
    people_leaf: dict[str, float] = defaultdict(float)
    countries = {}
    names = country_names()
    for f in sorted(STATS.glob("*.json")):
        st = json.loads(f.read_text())
        iso = st["iso3"]
        for g, v in st["people"].items():
            people_leaf[g] += v
        src_file = SOURCES / iso / "source.yaml"
        src = yaml.safe_load(src_file.read_text()) if src_file.exists() else {}
        tier = str(src.get("tier", "4"))
        gid_of = {n["id"]: n["gid"] for n in raw}
        top = sorted(((gid_of[g], v) for g, v in st["people"].items()), key=lambda x: -x[1])[:15]
        countries[iso] = {
            "name": names.get(iso, src.get("name", iso)), "tier": tier, "tier_label": TIER_LABEL.get(tier, ""),
            "year": src.get("year"), "title": src.get("title", "Tier 4 world model"), "publisher": src.get("publisher", ""),
            "url": src.get("url", ""), "licence": src.get("licence", ""), "basis": src.get("category_basis", ["modelled"]),
            "problems": src.get("known_problems", []), "stale": bool(src.get("stale", False)),
            "estimated": tier == "4", "unit_level": src.get("unit_level", ""), "people": round(sum(st["people"].values())),
            "top": [[g, round(v)] for g, v in top],
        }
    # Roll leaf counts up the tree.
    total: dict[str, float] = defaultdict(float)
    by_id = {n["id"]: n for n in raw}
    for gid, v in people_leaf.items():
        x = gid
        while x:
            total[x] += v
            x = by_id[x]["parent"]
    gid = {n["id"]: n["gid"] for n in raw}
    nodes = []
    for n in raw:
        nodes.append({"g": n["gid"], "id": n["id"], "n": n["name"], "lv": n["level"],
                      "p": gid[n["parent"]] if n["parent"] else None, "e": n.get("endonym"),
                      "a": n.get("alt_names") or [], "t": n.get("tags") or [], "c": round(total.get(n["id"], 0))})
    l1 = [{"gid": n["gid"], "id": n["id"], "name": n["name"], "hex": colours["l1"][n["id"]]["hex"]} for n in raw if n["level"] == 1]
    out = DATA / "web"
    out.mkdir(parents=True, exist_ok=True)
    (out / "groups.json").write_text(json.dumps({"l1": l1, "nodes": nodes, "full_zoom": FULL_ZOOM, "thin": THIN,
                                                 "people_per_dot": PEOPLE_PER_DOT}, ensure_ascii=False, separators=(",", ":")))
    (out / "countries.json").write_text(json.dumps(countries, ensure_ascii=False, separators=(",", ":")))
    print(f"{len(nodes)} nodes, {len(countries)} countries -> {out}")


if __name__ == "__main__":
    build()
