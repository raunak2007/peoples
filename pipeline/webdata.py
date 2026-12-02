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


# Brief section 5: census or survey shares predate recent mass displacement.
STALE = {"SYR", "UKR", "SDN", "SSD", "MMR", "AFG", "VEN", "PSE"}
MODEL_PROBLEMS = [
    "Estimated, not counted: group shares come from national figures and an old homeland map, not from local data.",
    "Homeland polygons date from the 1960s Atlas Narodov Mira (GREG); migration and urbanisation since then are only roughly reflected by mixing 30% of the national composition into cities.",
    "Immigrant and refugee populations are not included unless the national shares include them.",
]


def model_source(iso: str, st: dict) -> dict:
    """Source record for a country built only by the Tier 4 world model."""
    m = st.get("meta", {})
    has_targets = (SOURCES / iso / "national_targets.csv").exists()
    if has_targets:
        shares = "national census shares (sources/%s/national_targets.csv)" % iso
    elif m.get("targets"):
        shares = "Ethnic Power Relations 2021 group sizes"
    else:
        shares = "the homeland map alone (no national shares available)"
    return {
        "tier": "4", "title": f"Estimated from the GREG homeland map fitted to {shares}",
        "publisher": "World Ethnicity Dot Map model (pipeline/model_tier4.py)",
        "url": "", "year": "2025 grid; shares 2021 or census year",
        "licence": "Derived from GREG (no licence stated), EPR 2021 (CC BY-NC-SA 4.0), WorldPop (CC BY 4.0)",
        "category_basis": ["modelled"], "unit_level": "Homeland polygons crossed with urban/rural 100 m cells",
        "known_problems": MODEL_PROBLEMS + ([f"Homeland names not matched to groups: {', '.join(m['unmapped_greg'][:8])}"] if m.get("unmapped_greg") else []),
        "stale": iso in STALE,
    }


def shade_colours(raw: list[dict], people: dict[str, float], colours: dict) -> dict[str, str]:
    """Per-node colours: every leaf a shade of its L1 colour (D-029).

    The largest leaf of an L1 keeps the exact L1 colour. Each L2 cluster gets a small hue offset
    (largest 0, then ±7°, ±14° …, capped at ±21°); within a cluster, leaves step through
    lightness offsets. Offsets are small so families stay distinct (the palette check is on L1s).
    """
    from .palette import oklch_to_hex
    kids: dict[str, list[str]] = defaultdict(list)
    for n in raw:
        if n["parent"]:
            kids[n["parent"]].append(n["id"])
    leaves_under: dict[str, list[str]] = {}
    def leaves(x: str) -> list[str]:
        if x not in leaves_under:
            leaves_under[x] = [x] if not kids.get(x) else [l for k in kids[x] for l in leaves(k)]
        return leaves_under[x]
    out: dict[str, str] = {}
    hue_steps = [0, 7, -7, 14, -14, 21, -21]
    l_steps = [0, 0.06, -0.05, 0.10, -0.08, 0.03, -0.03, 0.08]
    for l1 in (n["id"] for n in raw if n["level"] == 1):
        L, C, h = colours["l1"][l1]["oklch"]
        out[l1] = colours["l1"][l1]["hex"]
        l2s = sorted(kids.get(l1, []), key=lambda k: -sum(people.get(x, 0) for x in leaves(k)))
        for i, l2 in enumerate(l2s):
            dh = hue_steps[i % len(hue_steps)]
            out[l2] = oklch_to_hex(L, C, h + dh)
            lv = sorted(leaves(l2), key=lambda x: -people.get(x, 0))
            for j, leaf in enumerate(lv):
                dl = l_steps[j % len(l_steps)]
                out[leaf] = oklch_to_hex(min(0.92, max(0.56, L + dl)), C, h + dh)
            for k in kids.get(l2, []):      # L3 parents of L4s: colour of their largest leaf
                if kids.get(k):
                    out[k] = out[max(leaves(k), key=lambda x: people.get(x, 0))]
        # The largest leaf of the whole L1 is shown in the exact L1 colour.
        big = max(leaves(l1), key=lambda x: people.get(x, 0))
        if people.get(big, 0) > 0:
            out[big] = colours["l1"][l1]["hex"]
    return out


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
        src = yaml.safe_load(src_file.read_text()) if src_file.exists() else model_source(iso, st)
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
    shade = shade_colours(raw, people_leaf, colours)
    nodes = []
    for n in raw:
        nodes.append({"g": n["gid"], "id": n["id"], "n": n["name"], "lv": n["level"],
                      "p": gid[n["parent"]] if n["parent"] else None, "e": n.get("endonym"),
                      "a": n.get("alt_names") or [], "t": n.get("tags") or [], "c": round(total.get(n["id"], 0)),
                      "h": shade.get(n["id"])})
    # Top-level selectable groups (D-033): synthetic nodes above the L1 families. L2s listed as
    # `extra` move under their top-level group; their family's count drops accordingly.
    from .taxonomy import macro_groups
    macros, _ = macro_groups(raw)
    l1_of = {n["id"]: tax.l1_of(n["id"]) for n in raw}
    for x in nodes:
        x["l"] = gid[l1_of[x["id"]]]
    node_by_id = {x["id"]: x for x in nodes}
    for i, m in enumerate(macros):
        mg = 70001 + i
        members = [node_by_id[k] for k in m.get("members", [])]
        extras = [node_by_id[k] for k in m.get("extra", [])]
        for e in extras:
            fam = node_by_id[l1_of[e["id"]]]
            fam["c"] -= e["c"]
            e["p"] = mg
        for f in members:
            f["p"] = mg
        # colour of the group's family (a group made only of borrowed branches takes their family's)
        anchor = m["members"][0] if m.get("members") else l1_of[m["extra"][0]]
        nodes.append({"g": mg, "id": "macro." + m["id"], "n": m["name"], "lv": 0, "p": None, "e": None, "a": [], "t": [],
                      "c": sum(x["c"] for x in members) + sum(x["c"] for x in extras),
                      "h": colours["l1"][anchor]["hex"], "l": gid[anchor]})
    l1 = [{"gid": n["gid"], "id": n["id"], "name": n["name"], "hex": colours["l1"][n["id"]]["hex"]} for n in raw if n["level"] == 1]
    out = DATA / "web"
    out.mkdir(parents=True, exist_ok=True)
    (out / "groups.json").write_text(json.dumps({"l1": l1, "macro": [{"g": 70001 + i, "id": m["id"], "name": m["name"]} for i, m in enumerate(macros)], "nodes": nodes, "full_zoom": FULL_ZOOM, "thin": THIN,
                                                 "people_per_dot": PEOPLE_PER_DOT}, ensure_ascii=False, separators=(",", ":")))
    (out / "countries.json").write_text(json.dumps(countries, ensure_ascii=False, separators=(",", ":")))
    print(f"{len(nodes)} nodes, {len(countries)} countries -> {out}")


if __name__ == "__main__":
    build()
