#!/usr/bin/env bash
# Renders banner.html to ../banner-light.png and ../banner-dark.png at 2x, and
# icon.svg to the plugin icon.
# Needs Chromium (set CHROME for another binary), rsvg-convert, and a connection
# for the fonts.
set -eu
cd "$(dirname "${BASH_SOURCE[0]}")"
for theme in light dark; do
  "${CHROME:-chromium}" --headless --disable-gpu --hide-scrollbars \
    --force-device-scale-factor=2 --window-size=1280,400 \
    --default-background-color=00000000 --virtual-time-budget=10000 \
    --screenshot="$PWD/../banner-$theme.png" "file://$PWD/banner.html#$theme" 2>/dev/null
done

rsvg-convert -w 512 -h 512 icon.svg -o ../../plugin/.claude-plugin/icon.png
