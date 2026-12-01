"""Check and merge staged L3/L4 nodes into taxonomy/groups.yaml.

Staging files are YAML lists of nodes without `gid`:
  taxonomy/l3/<anything>.yaml        (taxonomy seeding)
  sources/<ISO3>/new_groups.yaml     (nodes an adapter needs)

    python -m pipeline.taxonomy_merge check [FILES...]   # validate staged files against the tree
    python -m pipeline.taxonomy_merge merge [FILES...]   # assign frozen gids and append to groups.yaml

Merging never renumbers existing nodes. A staged node whose id already exists is skipped
(reported) unless its fields differ, which is reported as a conflict and blocks the merge.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

from .taxonomy import GROUPS, ROOT, TAGS, load_groups, validate_taxonomy

ID_RE = re.compile(r"^[a-z]+(\.[a-z0-9_]+){1,2}$")
FIELDS = ["id", "name", "level", "parent", "endonym", "alt_names", "tags", "external", "notes"]


def staged_files(args: list[str]) -> list[Path]:
    if args:
        return [Path(a) for a in args]
    return sorted((ROOT / "taxonomy" / "l3").glob("*.yaml")) + sorted((ROOT / "sources").glob("*/new_groups.yaml"))


def normalise(n: dict) -> dict:
    out = {k: n.get(k) for k in FIELDS}
    out["alt_names"] = list(out["alt_names"] or [])
    out["tags"] = list(out["tags"] or [])
    ext = out["external"] or {}
    out["external"] = {"wikidata": ext.get("wikidata"), "glottolog": ext.get("glottolog"), "epr": ext.get("epr")}
    out["notes"] = out["notes"] or ""
    return out


def _l1_of(nodes: dict, nid: str | None) -> str | None:
    while nid is not None and nodes.get(nid, {}).get("parent"):
        nid = nodes[nid]["parent"]
    return nid


def check(files: list[Path]) -> tuple[list[dict], list[str], list[str]]:
    raw, tax = load_groups()
    existing = {n["id"]: n for n in raw}
    staged: dict[str, tuple[dict, Path]] = {}
    errors, skipped = [], []
    for f in files:
        data = yaml.safe_load(f.read_text()) or []
        if not isinstance(data, list):
            errors.append(f"{f}: top level must be a list")
            continue
        for n in data:
            nid = n.get("id", "?")
            where = f"{f.name}:{nid}"
            if not isinstance(nid, str) or not ID_RE.match(nid):
                errors.append(f"{where}: id must look like 'l1.slug' or 'l1.slug.sub' (lowercase, digits, _)")
                continue
            if "gid" in n:
                errors.append(f"{where}: do not set gid in staging files")
            if n.get("level") not in (3, 4):
                errors.append(f"{where}: level must be 3 or 4")
            if not n.get("name"):
                errors.append(f"{where}: missing name")
            bad = set(n.get("tags") or []) - TAGS
            if bad:
                errors.append(f"{where}: unknown tags {sorted(bad)}")
            nn = normalise(n)
            if nid in existing:
                old = {k: existing[nid].get(k) for k in ("name", "level", "parent")}
                if old != {k: nn[k] for k in ("name", "level", "parent")}:
                    errors.append(f"{where}: conflicts with existing node {old}")
                else:
                    skipped.append(nid)
                continue
            if nid in staged:
                prev, pf = staged[nid]
                if {k: prev[k] for k in ("name", "level", "parent")} != {k: nn[k] for k in ("name", "level", "parent")}:
                    errors.append(f"{where}: defined differently in {pf.name}")
                else:
                    skipped.append(nid)
                continue
            staged[nid] = (nn, f)
    # parents and levels
    allnodes = {**{k: v for k, v in existing.items()}, **{k: v[0] for k, v in staged.items()}}
    for nid, (n, f) in staged.items():
        p = allnodes.get(n["parent"])
        if p is None:
            errors.append(f"{f.name}:{nid}: parent {n['parent']!r} not found")
        elif p["level"] != n["level"] - 1:
            errors.append(f"{f.name}:{nid}: level {n['level']} under level-{p['level']} parent {n['parent']}")
        if p is not None and nid.split(".")[0] != _l1_of(allnodes, n["parent"]):
            errors.append(f"{f.name}:{nid}: id prefix should be its family's L1 id ({_l1_of(allnodes, n['parent'])})")
    return [v[0] for v in staged.values()], errors, skipped


def merge(files: list[Path]) -> int:
    new, errors, skipped = check(files)
    if errors:
        print("\n".join(errors))
        print(f"{len(errors)} errors; nothing merged")
        return 1
    raw, _ = load_groups()
    used = {n["gid"] for n in raw}
    nxt = max([g for g in used if g >= 1000], default=999) + 1
    # parents before children
    new.sort(key=lambda n: n["level"])
    out = []
    for n in new:
        while nxt in used:
            nxt += 1
        node = {"id": n["id"], "gid": nxt, **{k: n[k] for k in FIELDS if k != "id"}}
        used.add(nxt)
        out.append(node)
    candidate = raw + out
    colours = yaml.safe_load((ROOT / "taxonomy" / "colours.yaml").read_text())
    errs = validate_taxonomy(candidate, colours)
    if errs:
        print("\n".join(errs))
        return 1
    with GROUPS.open("a") as f:
        yaml.safe_dump(out, f, sort_keys=False, allow_unicode=True, width=120)
    print(f"merged {len(out)} nodes (gids {out[0]['gid'] if out else '-'}..{out[-1]['gid'] if out else '-'}); {len(skipped)} already present")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "merge"])
    ap.add_argument("files", nargs="*")
    a = ap.parse_args(argv)
    files = staged_files(a.files)
    if a.cmd == "check":
        new, errors, skipped = check(files)
        print("\n".join(errors))
        print(f"{len(new)} new nodes, {len(skipped)} already present, {len(errors)} errors")
        return 1 if errors else 0
    return merge(files)


if __name__ == "__main__":
    sys.exit(main())
