"""Build the GitHub Pages site: index.html at the repo root, data under site/.

    python3 scripts/build_site.py            # after pipeline.webdata

web/preview.html is the page (also published as an artifact, whose host adds the document
skeleton); this wraps it as a standalone page and points it at site/ with <base>.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<base href="/site/">
<meta name="description" content="Every person on Earth as coloured dots by ancestry group, from censuses, surveys and a homeland model.">
<meta property="og:image" content="https://peoples.theojaffee.net/site/thumb.png">
<link rel="stylesheet" href="https://unpkg.com/maplibre-gl@5.9.0/dist/maplibre-gl.css">
<script src="https://unpkg.com/maplibre-gl@5.9.0/dist/maplibre-gl.js"></script>
<script src="https://unpkg.com/pmtiles@4.5.0/dist/pmtiles.js"></script>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 16 16%22%3E%3Ccircle cx=%224%22 cy=%225%22 r=%222.5%22 fill=%22%236ea8fe%22/%3E%3Ccircle cx=%2211%22 cy=%224%22 r=%222.5%22 fill=%22%23f0614a%22/%3E%3Ccircle cx=%228%22 cy=%2211%22 r=%222.5%22 fill=%22%2340c463%22/%3E%3C/svg%3E">
"""


def main() -> None:
    if "--page-only" not in sys.argv:
        subprocess.run([sys.executable, str(ROOT / "scripts" / "build_preview.py"), str(SITE), "--no-chunks"], check=True)
        subprocess.run([sys.executable, str(ROOT / "scripts" / "site_tiles.py"), str(SITE)], check=True)
        for f in SITE.glob("dots_*.txt"):      # the website loads tiles, not the artifact's dot chunks
            f.unlink()
    src = (ROOT / "web" / "preview.html").read_text(encoding="utf-8")
    src = src.replace('<link rel="artifact-thumbnail" href="thumb.png">\n', "")
    src = src.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
    i = src.index('<div id="map"')
    (ROOT / "index.html").write_text(HEAD + src[:i] + "</head>\n<body>\n" + src[i:] + "\n</body>\n</html>\n", encoding="utf-8")
    (ROOT / ".nojekyll").touch()
    print("site ->", ROOT / "index.html", SITE)


if __name__ == "__main__":
    main()
