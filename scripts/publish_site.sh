#!/usr/bin/env bash
# Publish the website and keep the repository small: the large site files (dot tiles) are
# removed from all earlier commits, then the current ones are committed on top and pushed.
# Rewrites history on origin/main (force push): code history is kept, old tile files are not.
#
#   scripts/publish_site.sh "commit message"
set -euo pipefail
cd "$(dirname "$0")/.."
msg=${1:-"Update site data"}
BIG='site/*.pmtiles site/dots_*.txt'
keep=$(mktemp -d)                      # filter-branch rewrites the checkout too: keep the new files aside
cp -a site index.html .nojekyll "$keep"/
restore() { rm -rf site && cp -a "$keep"/site "$keep"/index.html "$keep"/.nojekyll . && rm -rf "$keep"; }
trap 'echo "publish failed; restoring the new site files"; restore' ERR
git checkout -q -- site index.html .nojekyll 2>/dev/null || true   # clean tree for filter-branch
FILTER_BRANCH_SQUELCH_WARNING=1 git filter-branch -f --index-filter "git rm -q --cached --ignore-unmatch $BIG" -- main
rm -rf .git/refs/original
git reflog expire --expire=now --all
git gc -q --prune=now
trap - ERR
restore
git add index.html site .nojekyll
git -c user.name="worlddots agent" -c user.email="noreply@anthropic.com" commit -q -m "$msg

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01W1caks46CZ4g8WEHSoumbv"
for i in 1 2 3 4; do git push -q --force origin main && break; sleep $((2**i)); done
du -sh .git
