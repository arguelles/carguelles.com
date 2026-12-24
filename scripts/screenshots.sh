#!/usr/bin/env bash
# Build the site, serve it locally, and screenshot every page at 1440 and 390 px into screenshots/.
# Usage: scripts/screenshots.sh [page-path ...]   (default: every index.html)
set -euo pipefail
cd "$(dirname "$0")/.."
PORT=8765
OUT=screenshots
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
rm -rf public-shots && hugo --minify --destination public-shots --baseURL "http://127.0.0.1:$PORT/" >/dev/null
mkdir -p "$OUT"
(cd public-shots && python3 -m http.server "$PORT" >/dev/null 2>&1 &)
sleep 1
trap 'pkill -f "http.server $PORT" || true' EXIT
if [ $# -gt 0 ]; then pages=("$@"); else
  pages=()
  while IFS= read -r f; do pages+=("${f#public-shots}"); done < <(cd public-shots && find . -name index.html | sed 's#^\./##; s#index\.html$##' | sed 's#^#/#')
fi
for p in "${pages[@]}"; do
  name=$(echo "$p" | sed 's#^/##; s#/$##; s#/#-#g'); [ -z "$name" ] && name=home
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size=1440,2200 --virtual-time-budget=4000 \
    --screenshot="$OUT/$name-1440.png" "http://127.0.0.1:$PORT$p" 2>/dev/null
  # Headless Chrome will not lay out narrower than ~500 px, so the phone view is an iframe of 390 px.
  mkdir -p public-shots/_m
  printf '<!doctype html><body style="margin:0;background:#888"><iframe src="%s" style="width:390px;height:2600px;border:0;display:block"></iframe></body>' "$p" > "public-shots/_m/$name.html"
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size=500,2600 --virtual-time-budget=4000 \
    --screenshot="$OUT/$name-390.png" "http://127.0.0.1:$PORT/_m/$name.html" 2>/dev/null
  echo "$p -> $OUT/$name-{1440,390}.png"
done
rm -rf public-shots
