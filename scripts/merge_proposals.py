"""Merge regional proposal files (taxonomy/proposed/*) into the shared taxonomy files.

    python3 scripts/merge_proposals.py [--dry-run] [--only PREFIX]   (PREFIX: only files starting with it)

*_new_leaves.csv  -> new nodes in taxonomy/groups.yaml (next free gid, level = parent's + 1)
*_renames.csv     -> new names (old name kept in alt_names)
*_overrides.csv   -> taxonomy/diaspora_overrides.csv (a (destination, origin) pair replaces any
                     existing rows for that pair)
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "taxonomy" / "proposed"


def main(dry: bool, only: str = "") -> None:
    g = ROOT / "taxonomy" / "groups.yaml"
    text = g.read_text()
    nodes = yaml.safe_load(text)
    by = {n["id"]: n for n in nodes}
    retired = yaml.safe_load((ROOT / "taxonomy" / "retired.yaml").read_text()) or []
    used = {n["gid"] for n in nodes} | {r.get("gid") for r in (retired if isinstance(retired, list) else retired.get("retired", []))}
    nxt = max(x for x in used if isinstance(x, int) and x < 60000) + 1
    added, renamed, problems = [], 0, []
    parents_before = {n.get("parent") for n in nodes}
    for f in sorted(P.glob(only + "*_new_leaves.csv")):
        for r in csv.DictReader(f.open(encoding="utf-8")):
            i, par = r["id"].strip(), r["parent_id"].strip()
            if not i or i in by:
                problems.append(f"{f.name}: {i} exists or empty"); continue
            if par not in by:
                problems.append(f"{f.name}: {i} parent {par} missing"); continue
            if par not in parents_before:
                problems.append(f"{f.name}: {i} parent {par} is a leaf with people of its own; propose under its parent instead"); continue
            node = {"id": i, "gid": nxt, "name": r["name"].strip(), "level": by[par]["level"] + 1, "parent": par,
                    "endonym": (r.get("endonym") or None), "alt_names": [a for a in (r.get("alt_names") or "").split("|") if a],
                    "tags": [], "external": {"wikidata": None, "glottolog": None, "epr": None},
                    "notes": f"Proposal ({f.name.split('_new')[0]}): {r.get('reason', '')} Source: {r.get('source', '')}".strip()}
            nxt += 1
            nodes.append(node); by[i] = node; added.append(i)
    for f in sorted(P.glob(only + "*_renames.csv")):
        for r in csv.DictReader(f.open(encoding="utf-8")):
            n = by.get(r["id"].strip())
            if not n:
                problems.append(f"{f.name}: rename {r['id']} missing"); continue
            old = n["name"]
            if old != r["new_name"].strip():
                n["name"] = r["new_name"].strip()
                n["alt_names"] = (n.get("alt_names") or []) + ([old] if old not in (n.get("alt_names") or []) else [])
                renamed += 1
    ov = ROOT / "taxonomy" / "diaspora_overrides.csv"
    base = list(csv.DictReader(ov.open(encoding="utf-8")))
    cols = list(base[0].keys())
    new_rows = []
    for f in sorted(P.glob(only + "*_overrides.csv")):
        new_rows += list(csv.DictReader(f.open(encoding="utf-8")))
    pairs = {(r["destination_iso3"], r["origin_iso3"]) for r in new_rows}
    merged = [r for r in base if (r["destination_iso3"], r["origin_iso3"]) not in pairs] + [{k: r.get(k, "") for k in cols} for r in new_rows]
    print(f"new leaves {len(added)}, renames {renamed}, override rows {len(new_rows)} ({len(pairs)} pairs)")
    for p in problems:
        print("PROBLEM", p)
    if dry:
        return
    g.write_text(yaml.safe_dump(nodes, allow_unicode=True, sort_keys=False, width=120))
    w = csv.DictWriter(ov.open("w", newline="", encoding="utf-8"), fieldnames=cols)
    w.writeheader(); w.writerows(merged)


if __name__ == "__main__":
    a = sys.argv[1:]
    main("--dry-run" in a, a[a.index("--only") + 1] if "--only" in a else "")
