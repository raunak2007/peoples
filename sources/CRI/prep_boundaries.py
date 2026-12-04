"""Build the 2011 distrito polygons the adapter reads (run once; not part of the build).

    python3 sources/CRI/prep_boundaries.py

Input: geoBoundaries gbOpen CRI ADM3 and ADM2 (INEC 2022 distritos and cantones, CC BY 4.0;
https://www.geoboundaries.org/api/current/gbOpen/CRI/ADM3/), downloaded to data/raw/cri/bound/.
ADM3 has names but no codes, so each 2011 distrito (code and name from the census birthplace table,
cantón from the ethnic table) is matched to the 2022 polygon with the same name in the same cantón
(cantón of a polygon = ADM2 polygon holding its representative point; spelling differences such as
the file's 'Pepas Blancas' for Peñas Blancas matched by closest name). The 20 distritos created
since 2011 join the matched distrito they share the longest border with inside their 2022 cantón
(nearest if none: Isla del Coco). Output: data/raw/cri/bound/cri_distritos2011.parquet (simplified
to ~10 m) and sources/CRI/distritos_2022_to_2011.csv.
"""
from __future__ import annotations

import difflib
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent))
import adapter as A  # noqa: E402

B = A.BND
CANTON_FIX = {"valverde vega": "sarchi", "alfaro ruiz": "zarcero", "palmares": "palmeras"}   # 2011 name -> geoBoundaries ADM2 name


def main():
    g3 = gpd.read_file(B / "geoBoundaries-CRI-ADM3.geojson").to_crs(4326)
    g2 = gpd.read_file(B / "geoBoundaries-CRI-ADM2.geojson").to_crs(4326)
    pt = g3.copy()
    pt["geometry"] = g3.geometry.representative_point()
    j = gpd.sjoin(pt, g2[["shapeName", "geometry"]].rename(columns={"shapeName": "canton22"}), how="left", predicate="within")
    g3["canton22"] = j["canton22"].groupby(level=0).first()
    g3["cn"], g3["dn"] = g3.canton22.map(A._n), g3.shapeName.map(A._n)
    d, _ = A.read_birth()
    e = A.read_ethnic()
    parent = {}
    for code, name in zip(d.code, d.name):
        cn = A._n(e.at[code, "canton"])
        cn = CANTON_FIX.get(cn, cn)
        dn = A._n(name)
        free = ~g3.index.isin(list(parent))
        m = g3[free & (g3.dn == dn) & (g3.cn == cn)]
        if len(m) == 0:                               # moved to a new cantón since 2011 (Río Cuarto, Monteverde, Puerto Jiménez)
            m = g3[free & (g3.dn == dn)]
            if len(m) != 1:
                c = g3[free & (g3.cn == cn)]
                best = difflib.get_close_matches(dn, c.dn.tolist(), n=1, cutoff=0.75)
                m = c[c.dn == best[0]] if best else m.iloc[:0]
        if len(m) == 0:
            raise ValueError(f"no polygon for {code} {name}")
        parent[m.index[0]] = (code, "name")
    gm = g3.to_crs(5367)                              # CRTM05, metres
    for i in g3.index[~g3.index.isin(list(parent))]:
        same = gm[(g3.canton22 == g3.at[i, "canton22"]) & g3.index.isin(list(parent))]
        if len(same) == 0:
            same = gm[g3.index.isin(list(parent))]
        shared = same.geometry.boundary.intersection(gm.at[i, "geometry"].boundary).length
        k = shared.idxmax() if shared.max() > 0 else same.geometry.distance(gm.at[i, "geometry"]).idxmin()
        parent[i] = (parent[k][0], "joined")
    g3["unit_id"] = [parent[i][0] for i in g3.index]
    g3["how"] = [parent[i][1] for i in g3.index]
    xw = g3[["shapeName", "canton22", "shapeID", "unit_id", "how"]].rename(columns={"shapeName": "distrito_2022", "canton22": "canton_2022", "unit_id": "code_2011"})
    xw["distrito_2011"] = xw.code_2011.map(dict(zip(d.code, d.name)))
    xw.to_csv(HERE / "distritos_2022_to_2011.csv", index=False)
    u = g3.dissolve(by="unit_id")[["geometry"]].reset_index()
    u["geometry"] = u.geometry.make_valid().simplify(0.0001, preserve_topology=True)
    u.to_parquet(B / "cri_distritos2011.parquet")
    print(len(u), "distritos;", int((xw.how == "joined").sum()), "2022 distritos joined to a 2011 parent")


if __name__ == "__main__":
    main()
