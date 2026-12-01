#!/usr/bin/env bash
# Download WorldPop Global2 R2025A v1, 2025, constrained 100 m grids for every country.
# Usage: scripts/fetch_worldpop.sh [ISO3 ...]   (default: every country in the release index)
# Skips files whose size already matches the server's Content-Length.
set -u
BASE=https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/2025
OUT="$(dirname "$0")/../data/raw/worldpop"
mkdir -p "$OUT"
if [ $# -gt 0 ]; then isos="$*"; else
  curl -sS -m 60 "$BASE/" | grep -oE 'href="[A-Z]{3}/"' | cut -c7-9 > "$OUT/isos.txt"; isos=$(cat "$OUT/isos.txt"); fi
fetch() {
  iso=$1; lc=$(echo "$iso" | tr A-Z a-z)
  url="$BASE/$iso/v1/100m/constrained/${lc}_pop_2025_CN_100m_R2025A_v1.tif"
  f="$OUT/${lc}_pop_2025.tif"
  want=$(curl -sSI -m 30 "$url" | tr -d '\r' | awk 'tolower($1)=="content-length:"{print $2}' | tail -1)
  [ -z "$want" ] && { echo "MISSING $iso"; return; }
  [ -f "$f" ] && [ "$(stat -c%s "$f")" = "$want" ] && { echo "have $iso"; return; }
  for t in 1 2 3 4; do
    curl -sS -m 3600 -o "$f.part" "$url" && [ "$(stat -c%s "$f.part")" = "$want" ] && mv "$f.part" "$f" && { echo "got $iso $want"; return; }
    sleep $((t*10))
  done
  echo "FAILED $iso"
}
export -f fetch; export BASE OUT
printf '%s\n' $isos | xargs -P 4 -I{} bash -c 'fetch {}'
