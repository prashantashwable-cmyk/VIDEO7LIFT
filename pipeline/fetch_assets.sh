#!/usr/bin/env bash
# Download the open-source Devanagari fonts used by the film (SIL OFL 1.1).
set -euo pipefail
cd "$(dirname "$0")/../assets/fonts"
B=https://raw.githubusercontent.com/google/fonts/main/ofl
for f in tirodevanagarimarathi/TiroDevanagariMarathi-Regular.ttf tirodevanagarimarathi/TiroDevanagariMarathi-Italic.ttf \
         mukta/Mukta-Light.ttf mukta/Mukta-Regular.ttf mukta/Mukta-Medium.ttf mukta/Mukta-SemiBold.ttf \
         mukta/Mukta-Bold.ttf mukta/Mukta-ExtraBold.ttf; do
  [ -f "$(basename "$f")" ] || curl -sfL -o "$(basename "$f")" "$B/$f"
done
echo "fonts ready"
