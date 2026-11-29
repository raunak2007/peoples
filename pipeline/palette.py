"""Palette tools: OKLCH -> sRGB, colour-blindness simulation, neighbour contrast report.

    python -m pipeline.palette            # print the report
    python -m pipeline.palette --write    # also rewrite the hex values in taxonomy/colours.yaml

Distances are Euclidean in OKLab (a just-noticeable difference is about 0.02; 0.10 or more
reads as clearly different hues for small dots). CVD simulation uses the Machado, Oliveira &
Fernandes (2009) matrices at full severity, applied in linear sRGB.
"""
from __future__ import annotations

import argparse
import math
import re
from itertools import combinations
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
COLOURS = ROOT / "taxonomy" / "colours.yaml"

# Minimum OKLab distances the check enforces.
MIN_NEIGHBOUR = 0.10        # neighbouring L1s, normal vision
# neighbouring L1s under simulated colour-vision deficiency. Tritanopia is ~100x rarer than
# protan/deutan deficiency, so it gets a lower bar.
MIN_NEIGHBOUR_CVD = {"protan": 0.05, "deutan": 0.05, "tritan": 0.03}
MIN_ANY = 0.035             # any two L1s (legend must still tell them apart)
MIN_BG_DELTA_L = 0.40       # OKLab lightness gap to the basemap

MACHADO = {
    "protan": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
    "deutan": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
    "tritan": [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]],
}


def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(c: float) -> float:
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def oklab_to_linear(L: float, a: float, b: float) -> tuple[float, float, float]:
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    return (
        4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s,
    )


def linear_to_oklab(r: float, g: float, b: float) -> tuple[float, float, float]:
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (math.copysign(abs(v) ** (1 / 3), v) for v in (l, m, s))
    return (
        0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
        1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
        0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_,
    )


def oklch_to_hex(L: float, C: float, h: float) -> str:
    """Convert OKLCH to hex, reducing chroma until the colour is inside sRGB."""
    c = C
    while True:
        a, b = c * math.cos(math.radians(h)), c * math.sin(math.radians(h))
        rgb = oklab_to_linear(L, a, b)
        if all(-1e-6 <= v <= 1 + 1e-6 for v in rgb) or c <= 0:
            break
        c -= 0.002
    srgb = [round(255 * min(1, max(0, _linear_to_srgb(min(1, max(0, v)))))) for v in rgb]
    return "#{:02x}{:02x}{:02x}".format(*srgb)


def hex_to_linear(hx: str) -> tuple[float, float, float]:
    hx = hx.lstrip("#")
    return tuple(_srgb_to_linear(int(hx[i:i + 2], 16) / 255) for i in (0, 2, 4))


def simulate(lin: tuple[float, float, float], kind: str) -> tuple[float, float, float]:
    m = MACHADO[kind]
    return tuple(max(0.0, min(1.0, sum(m[i][j] * lin[j] for j in range(3)))) for i in range(3))


def dist(p, q) -> float:
    return math.dist(p, q)


def load() -> dict:
    return yaml.safe_load(COLOURS.read_text())


def report(cfg: dict) -> tuple[list[str], list[str]]:
    """Return (lines, failures)."""
    l1 = cfg["l1"]
    hexes = {k: oklch_to_hex(*v["oklch"]) for k, v in l1.items()}
    lab = {k: linear_to_oklab(*hex_to_linear(h)) for k, h in hexes.items()}
    cvd = {kind: {k: linear_to_oklab(*simulate(hex_to_linear(h), kind)) for k, h in hexes.items()}
           for kind in MACHADO}
    bg = linear_to_oklab(*hex_to_linear(cfg["basemap_background"]))
    lines, fails = [], []

    lines.append("Lightness gap to basemap (OKLab L):")
    for k in l1:
        d = lab[k][0] - bg[0]
        flag = "" if d >= MIN_BG_DELTA_L else "  << too dark"
        if flag:
            fails.append(f"{k} too close to basemap lightness ({d:.2f})")
        lines.append(f"  {k:5s} {hexes[k]}  {d:.2f}{flag}")

    lines.append("\nNeighbour pairs (normal / protan / deutan / tritan):")
    for a, b in cfg["neighbours"]:
        n = dist(lab[a], lab[b])
        c = {kind: dist(cvd[kind][a], cvd[kind][b]) for kind in MACHADO}
        flag = ""
        if n < MIN_NEIGHBOUR:
            flag += " << normal"
            fails.append(f"{a}/{b} normal-vision distance {n:.3f} < {MIN_NEIGHBOUR}")
        for kind, d in c.items():
            if d < MIN_NEIGHBOUR_CVD[kind]:
                flag += f" << {kind}"
                fails.append(f"{a}/{b} {kind} distance {d:.3f} < {MIN_NEIGHBOUR_CVD[kind]}")
        lines.append(f"  {a:5s}/{b:5s} {n:.3f} / {c['protan']:.3f} / {c['deutan']:.3f} / {c['tritan']:.3f}{flag}")

    lines.append("\nClosest pairs overall (normal vision):")
    allp = sorted((dist(lab[a], lab[b]), a, b) for a, b in combinations(l1, 2))
    for d, a, b in allp[:8]:
        lines.append(f"  {a:5s}/{b:5s} {d:.3f}")
        if d < MIN_ANY:
            fails.append(f"{a}/{b} indistinguishable in the legend ({d:.3f})")
    return lines, fails


def write_hex(cfg: dict) -> None:
    text = COLOURS.read_text()
    for k, v in cfg["l1"].items():
        hx = oklch_to_hex(*v["oklch"])
        text = re.sub(rf'(^  {re.escape(k)}:\s*\{{.*?hex: )"#[0-9a-f]{{6}}"', rf'\1"{hx}"', text, flags=re.M)
    COLOURS.write_text(text)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    cfg = load()
    if args.write:
        write_hex(cfg)
    lines, fails = report(cfg)
    print("\n".join(lines))
    print(f"\n{len(fails)} failures")
    for f in fails:
        print("  FAIL", f)


if __name__ == "__main__":
    main()
