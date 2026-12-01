"""Stage 1: load and validate the taxonomy (brief sections 4 and 7) and crosswalk files."""
from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
GROUPS = ROOT / "taxonomy" / "groups.yaml"
COLOURS = ROOT / "taxonomy" / "colours.yaml"

BASIS = {"self_id", "ancestry", "official_category", "race", "language", "religion",
         "birthplace", "citizenship", "residual", "modelled"}  # citizenship: DECISIONS D-008
CONFIDENCE = {"high", "medium", "low"}
TAGS = {"indigenous", "ethnoreligious", "at_risk", "undercounted"}
GID_RANGES = {1: (1, 99), 2: (101, 999), 3: (1000, 65535), 4: (1000, 65535)}
CROSSWALK_COLUMNS = ["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"]
SHARE_TOLERANCE = 1e-6


@dataclass
class Node:
    id: str
    gid: int
    name: str
    level: int
    parent: str | None
    raw: dict = field(repr=False)


@dataclass
class Taxonomy:
    nodes: dict[str, Node]

    def l1_of(self, node_id: str) -> str:
        n = self.nodes[node_id]
        seen = set()
        while n.parent is not None:
            if n.id in seen:
                raise ValueError(f"cycle at {n.id}")
            seen.add(n.id)
            n = self.nodes[n.parent]
        return n.id

    def children(self, node_id: str) -> list[Node]:
        return [n for n in self.nodes.values() if n.parent == node_id]

    def is_leaf(self, node_id: str) -> bool:
        return not self.children(node_id)


def load_groups(path: Path = GROUPS) -> tuple[list[dict], Taxonomy]:
    raw = yaml.safe_load(path.read_text()) or []
    nodes = {}
    for r in raw:
        nodes.setdefault(r["id"], Node(r["id"], r["gid"], r["name"], r["level"], r.get("parent"), r))
    return raw, Taxonomy(nodes)


def validate_taxonomy(raw: list[dict], colours: dict | None = None) -> list[str]:
    """Return a list of error strings; empty means valid."""
    errors: list[str] = []
    ids, gids = defaultdict(int), defaultdict(list)
    for r in raw:
        for key in ("id", "gid", "name", "level", "parent"):
            if key not in r:
                errors.append(f"{r.get('id', '?')}: missing field {key}")
        ids[r.get("id")] += 1
        gids[r.get("gid")].append(r.get("id"))
    errors += [f"duplicate id {i}" for i, c in ids.items() if c > 1]
    errors += [f"duplicate gid {g}: {v}" for g, v in gids.items() if len(v) > 1]
    if errors:
        return errors

    by_id = {r["id"]: r for r in raw}
    for r in raw:
        nid, lvl, parent = r["id"], r["level"], r["parent"]
        lo, hi = GID_RANGES.get(lvl, (None, None))
        if lo is None:
            errors.append(f"{nid}: level {lvl} not in 1-4")
            continue
        if not (isinstance(r["gid"], int) and lo <= r["gid"] <= hi):
            errors.append(f"{nid}: gid {r['gid']} outside range {lo}-{hi} for level {lvl}")
        if lvl == 1:
            if parent is not None:
                errors.append(f"{nid}: L1 node must have no parent")
            if "." in nid:
                errors.append(f"{nid}: L1 id must not contain '.'")
        else:
            if parent not in by_id:
                errors.append(f"{nid}: parent {parent!r} does not exist")
                continue
            if by_id[parent]["level"] != lvl - 1:
                errors.append(f"{nid}: level {lvl} but parent {parent} is level {by_id[parent]['level']}")
        bad_tags = set(r.get("tags") or []) - TAGS
        if bad_tags:
            errors.append(f"{nid}: unknown tags {sorted(bad_tags)}")

    # Cycles and L1 reachability; also the id prefix must name the L1.
    for r in raw:
        seen, cur = set(), r
        while cur["parent"] is not None:
            if cur["id"] in seen or cur["parent"] not in by_id:
                errors.append(f"{r['id']}: cycle or broken parent chain")
                break
            seen.add(cur["id"])
            cur = by_id[cur["parent"]]
        else:
            if cur["level"] != 1:
                errors.append(f"{r['id']}: chain ends at non-L1 node {cur['id']}")
            # Ids are stable and never renamed (brief section 4), so a node moved to another
            # family keeps its old prefix (D-031); new nodes still get their family's prefix
            # (enforced in pipeline.taxonomy_merge).

    retired_file = ROOT / "taxonomy" / "retired.yaml"
    if retired_file.exists():
        for r in yaml.safe_load(retired_file.read_text()) or []:
            if r["id"] in by_id:
                errors.append(f"retired id {r['id']} is in use again")
            if r["gid"] in {n["gid"] for n in raw}:
                errors.append(f"retired gid {r['gid']} ({r['id']}) is in use again")
    if colours is not None:
        l1 = {r["id"] for r in raw if r["level"] == 1}
        missing = l1 - set(colours.get("l1", {}))
        extra = set(colours.get("l1", {})) - l1
        errors += [f"L1 {m} has no colour" for m in sorted(missing)]
        errors += [f"colour defined for unknown L1 {e}" for e in sorted(extra)]
    return errors


def validate_crosswalk(path: Path, tax: Taxonomy) -> list[str]:
    errors: list[str] = []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != CROSSWALK_COLUMNS:
            return [f"{path}: header must be {','.join(CROSSWALK_COLUMNS)}"]
        shares: dict[str, float] = defaultdict(float)
        for i, row in enumerate(reader, start=2):
            where = f"{path.name}:{i}"
            if None in row or any(v is None for v in row.values()):
                errors.append(f"{where}: wrong number of fields (quote labels that contain commas)")
                continue
            gid = row["group_id"]
            if gid not in tax.nodes:
                errors.append(f"{where}: unknown group_id {gid!r}")
            if row["basis"] not in BASIS:
                errors.append(f"{where}: bad basis {row['basis']!r}")
            if row["confidence"] not in CONFIDENCE:
                errors.append(f"{where}: bad confidence {row['confidence']!r}")
            try:
                s = float(row["share"])
            except ValueError:
                errors.append(f"{where}: share {row['share']!r} is not a number")
                continue
            if not 0 < s <= 1:
                errors.append(f"{where}: share {s} outside (0, 1]")
            shares[row["source_code"]] += s
    for code, total in shares.items():
        if abs(total - 1) > SHARE_TOLERANCE:
            errors.append(f"{path.name}: shares for source_code {code!r} sum to {total:.6f}, not 1")
    return errors


def validate_all(root: Path = ROOT) -> list[str]:
    raw, tax = load_groups(root / "taxonomy" / "groups.yaml")
    colours = yaml.safe_load((root / "taxonomy" / "colours.yaml").read_text())
    errors = validate_taxonomy(raw, colours)
    if errors:
        return errors
    for cw in sorted((root / "sources").glob("*/crosswalk.csv")):
        errors += validate_crosswalk(cw, tax)
    return errors


def macro_groups(raw: list[dict] | None = None) -> tuple[list[dict], dict[str, str]]:
    """Top-level selectable groups (taxonomy/macro.yaml) and each node's macro id."""
    if raw is None:
        raw, _ = load_groups()
    macros = yaml.safe_load((ROOT / "taxonomy" / "macro.yaml").read_text())
    by_id = {n["id"]: n for n in raw}
    direct: dict[str, str] = {}
    for m in macros:
        for x in m.get("members", []) + m.get("extra", []):
            if x not in by_id:
                raise ValueError(f"macro {m['id']}: unknown node {x}")
            direct[x] = m["id"]
    out: dict[str, str] = {}
    for n in raw:
        x = n["id"]
        while x is not None and x not in direct:
            x = by_id[x]["parent"]
        if x is None:
            raise ValueError(f"{n['id']} belongs to no macro group")
        out[n["id"]] = direct[x]
    return macros, out
