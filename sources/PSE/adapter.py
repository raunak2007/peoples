"""Palestine (West Bank incl. East Jerusalem, and Gaza) at neighbourhood level (D-043).

Units: OCHA Palestinian communities (Voronoi cells, 2026 estimates), Gaza governorates west of
the Yellow Line (2026: displacement sites + remainder), CBS statistical areas in the West Bank
grid (East Jerusalem neighbourhoods, settlements) and post-2022 settlements. Built in
pipeline/isr_pse.py from sources/PSE/neighbourhoods (see README there).
"""
from __future__ import annotations

SOURCE_ID = "PSE"


def run():
    from pipeline.build import AdapterResult
    from pipeline import isr_pse
    units, counts = isr_pse.units("PSE")
    units = units.assign(admin_level=5, source_pop=units["pop"]).drop(columns="pop")
    counts = counts.assign(basis="official_category", confidence="medium", source_id=SOURCE_ID, year=2026)
    meta = {"sources": ["OCHA oPt Palestinian communities (PCBS 2017 census x governorate growth to 2026)",
                        "CBS localities 2025 and Census 2022 statistical areas (settlements, East Jerusalem)",
                        "SMC/IOM Gaza displacement site list Aug 2026; UNRWA Yellow Line May 2026; OCHA 2.1M total"],
            "unit_level": f"community / statistical area / Gaza governorate ({len(units)})"}
    return AdapterResult(counts=counts, units=units, meta=meta)
