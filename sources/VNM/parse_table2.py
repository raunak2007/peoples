"""Extract Table 2 (population by ethnic group and province) from the 2019 census 'Completed Results' PDF.

Text is extracted with `pdftotext -layout` (poppler). Each row is a label followed by nine
numbers (total/male/female for total, urban and rural); the label of a unit or a group can sit
on the line before its numbers (page breaks, two-line region names). Every row is checked:
total = male + female = urban + rural, and every unit's groups sum to its total.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

NUM = r"(?:\d{1,3}(?: \d{3})*|-)"
ROW = re.compile(rf"^\s*(?P<label>.*?)\s{{2,}}(?P<nums>{NUM}(?:\s{{2,}}{NUM}){{8}})\s*$")
NUMS_ONLY = re.compile(rf"^\s*(?P<nums>{NUM}(?:\s{{2,}}{NUM}){{8}})\s*$")


def _n(s: str) -> int:
    return 0 if s == "-" else int(s.replace(" ", ""))


def extract_text(pdf: Path) -> list[str]:
    out = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], check=True, capture_output=True).stdout.decode("utf-8")
    return out.splitlines()


def table2(pdf: Path) -> list[tuple[str, str, list[int]]]:
    """[(unit label, group label, [9 numbers])], unit rows have group label ''."""
    lines = extract_text(pdf)
    start = next(i for i, l in enumerate(lines) if l.strip() == "Biểu - Table 2")
    end = next(i for i, l in enumerate(lines) if l.strip() == "Biểu - Table 3")
    rows = []
    pending = None
    for l in lines[start:end]:
        s = l.strip()
        if not s or s.startswith("Biểu") or "Unit: Persons" in s or s.startswith(("Tổng số", "Dân tộc", "Ethnic group", "Chung", "Total", "DÂN SỐ", "POPULATION")):
            continue
        m = ROW.match(l)
        if m and m.group("label").strip():
            rows.append((m.group("label").strip(), [_n(x) for x in re.split(r"\s{2,}", m.group("nums").strip())]))
            pending = None
            continue
        m = NUMS_ONLY.match(l)
        if m:
            if pending is None:
                raise ValueError(f"numbers without a label: {l!r}")
            rows.append((pending, [_n(x) for x in re.split(r"\s{2,}", m.group("nums").strip())]))
            pending = None
            continue
        if re.fullmatch(r"\d{1,3}", s):  # page number
            continue
        pending = s  # a label whose numbers follow (or an English region name, overwritten later)
    return rows


def parse(pdf: Path, groups: list[str]) -> dict[str, dict[str, int]]:
    """{unit label: {group label: total persons}} for the country, 6 regions and 63 provinces."""
    gs = set(groups)
    out: dict[str, dict[str, int]] = {}
    unit = None
    totals: dict[str, int] = {}
    for label, v in table2(pdf):
        if v[0] != v[1] + v[2] or v[0] != v[3] + v[6] or v[3] != v[4] + v[5] or v[6] != v[7] + v[8]:
            raise ValueError(f"row does not add up: {label} {v}")
        if label in gs:
            if unit is None:
                raise ValueError(f"group row before any unit: {label}")
            if label in out[unit]:
                raise ValueError(f"{unit}: duplicate {label}")
            out[unit][label] = v[0]
        else:
            unit = label
            if unit in out:
                raise ValueError(f"duplicate unit {unit}")
            out[unit] = {}
            totals[unit] = v[0]
    for u, d in out.items():
        if sum(d.values()) != totals[u]:
            raise ValueError(f"{u}: groups sum {sum(d.values())} != total {totals[u]}")
    return out


def table1_districts(pdf: Path) -> dict[str, list[str]]:
    """{PROVINCE (upper-case label): [district names]} from Table 1 (population by district).

    Used only to check which province a boundary polygon's district belongs to."""
    lines = extract_text(pdf)
    start = next(i for i, l in enumerate(lines) if l.strip() == "Biểu - Table 1")
    end = next(i for i, l in enumerate(lines) if l.strip() == "Biểu - Table 2")
    out: dict[str, list[str]] = {}
    prov = None
    want_name = False
    for l in lines[start:end]:
        s = re.split(r"\s{2,}\d", l.strip())[0].strip()
        if not s or re.fullmatch(r"[\d\s,.-]+", s) or s.startswith(("Biểu", "Đơn vị", "Tổng số", "Chung", "Total")):
            continue
        k = re.match(r"^(Quận|Huyện|Thị xã|Thành phố)\s*-\s*(District|Town|City)\s*(.*)$", s)
        if k and k.group(3).strip().isupper():
            prov = k.group(3).strip(); out[prov] = []; want_name = False
            continue
        if s.isupper() and "ENTIRE" not in s and "/" not in s:
            prov = s; out[prov] = []; want_name = False
            continue
        if k:
            if k.group(3).strip():
                if prov: out[prov].append(k.group(3).strip())
                want_name = False
            else:
                want_name = True
            continue
        if want_name and prov:
            out[prov].append(s); want_name = False
    return out
