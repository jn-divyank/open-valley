#!/usr/bin/env bash
# Pushes main, then publishes the committed public/ folder as the gh-pages branch (GitHub Pages serves that).
set -euo pipefail
cd "$(dirname "$0")"
[ -z "$(git status --porcelain)" ] || { echo "commit your changes first"; exit 1; }
push() { for i in 1 2 3 4; do git push -q origin "$1" && return 0; sleep $((2**i)); done; return 1; }
push main:main
tree=$(git rev-parse HEAD:public)
git fetch -q origin gh-pages:refs/remotes/origin/gh-pages 2>/dev/null || true
parent=$(git rev-parse -q --verify refs/remotes/origin/gh-pages || true)
if [ -n "$parent" ] && [ "$(git rev-parse "$parent^{tree}")" = "$tree" ]; then echo "site already up to date"; exit 0; fi
commit=$(git commit-tree "$tree" ${parent:+-p "$parent"} -m "Publish $(git rev-parse --short HEAD)")
push "$commit:refs/heads/gh-pages"
echo "published https://jn-divyank.github.io/open-valley/"
