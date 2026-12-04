"""Download the Dutch city herkomst tables by buurt into data/raw/nld/fine/ (run by hand; not part of the build).

    python3 sources/NLD/fetch_city.py [denhaag|rotterdam|utrecht|all]

Den Haag, Rotterdam and Utrecht publish their own register statistics on ABF "Swing" viewers, the same
platform as Provincies in Cijfers in Belgium; the anonymous viewer API client is reused from
sources/BEL/fetch_city.py. Each table is the population on 1 January of the latest year by buurt and the
city's herkomst classification (CBS herkomstland: own country of birth, else the mother's, else the father's):

- denhaag:   denhaag.incijfers.nl,  cube k_bevolking1,     dimension "Herkomst twaalfdeling" (12 groups)
- rotterdam: onderzoek010.nl,       cube bevolking_stand,  dimension herkomst11 (12 groups incl. Kaapverdie)
- utrecht:   utrecht.incijfers.nl,  cube bevolking_herkomstlftd_1, dimension herkomst7 (7 groups)

Amsterdam's table (BBGA, onderzoek.amsterdam.nl) was downloaded for the city-detail audit:
data/raw/nld/fine/ams_bbga_bevmig_2024_2026.csv.gz.
"""
from __future__ import annotations

import gzip
import io
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "sources" / "BEL"))
from fetch_city import Swing  # noqa: E402

FINE = ROOT / "data" / "raw" / "nld" / "fine"
CITIES = {
    "denhaag": ("denhaag.incijfers.nl", "k_bevolking1", ("herkomst", "herkomst")),
    "rotterdam": ("onderzoek010.nl", "bevolking_stand", ("dc_herkomst11", "herkomst11")),
    "utrecht": ("utrecht.incijfers.nl", "bevolking_herkomstlftd_1", ("dim_bevolking_herkomst7", "dim_bevolking_herkomst7")),
}


def fetch(city: str) -> None:
    host, var, dim = CITIES[city]
    sw = Swing(host)
    title, cols, rows = sw.table(var, "buurt", dim)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["buurt", "code"] + cols[1:])
    w.writerows(rows)
    w.writerow(["#title", title, host, var])
    FINE.mkdir(parents=True, exist_ok=True)
    (FINE / f"{city}_herkomst_buurt.csv.gz").write_bytes(gzip.compress(buf.getvalue().encode("utf-8")))
    print(city, title, len(rows), "rows", cols[:4])


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    for c in CITIES:
        if what in (c, "all"):
            fetch(c)
