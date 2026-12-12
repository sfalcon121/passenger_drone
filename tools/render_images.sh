#!/usr/bin/env bash
# Render the generic conceptual images into docs/images/ with headless Chromium.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
out="$here/../docs/images"
mkdir -p "$out"
chrome="${CHROME:-$(command -v chromium || command -v google-chrome-stable || command -v google-chrome)}"
for spec in "primary front" "primary water" "primary top" "quadplane front"; do
  set -- $spec
  "$chrome" --headless --no-sandbox --use-angle=swiftshader --enable-unsafe-swiftshader \
    --hide-scrollbars --window-size=1600,1000 --virtual-time-budget=20000 \
    --screenshot="$out/$1_$2.png" "file://$here/render/aircraft.html?model=$1&view=$2" 2>/dev/null
  echo "$out/$1_$2.png"
done
