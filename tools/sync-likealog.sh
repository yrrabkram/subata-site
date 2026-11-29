#!/bin/sh
# Copies the Likealog site (~/Projects/likealog/site) into likealog/ so it's served at
# subata.com/likealog/. Run this after changing the Likealog site, then commit here too.
set -e
cd "$(dirname "$0")/.."
SRC="$HOME/Projects/likealog/site"
rm -rf likealog && mkdir likealog
rsync -a --exclude .git --exclude .nojekyll --exclude 404.html --exclude .DS_Store "$SRC/" likealog/
# absolute URLs (canonical, link previews) point at the new address
find likealog -name '*.html' -exec sed -i '' \
  -e 's|https://yrrabkram.github.io/likealog-site/|https://subata.com/likealog/|g' \
  -e 's|<span>© 2026 Subata Labs, LLC</span>|<span>© 2026 <a href="/">Subata Labs, LLC</a></span>|' \
  -e 's|<footer>© 2026 Subata Labs, LLC|<footer>© 2026 <a href="/">Subata Labs, LLC</a>|' {} +
echo "Synced Likealog site into likealog/"
