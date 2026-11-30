#!/usr/bin/env bash
# Fetch the CC0 MakeHuman data used by aiec/characters (base mesh, targets, rig weights,
# system assets: skins, eyes, brows, lashes, teeth, hair, clothes, shoes).
#
#   bash aiec/tools/fetch_mh_assets.sh            # -> aiec/build/mh/{mpfb/data,assets}
#
# Only data files are extracted. The MPFB archive is the official Blender-extensions
# download (GPL add-on code + CC0 data); its Python code is NOT extracted or executed -
# aiec/characters/mh.py reads the data directly.
# Windows: run from Git Bash, or download the two zips by hand and extract the same way.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${AIEC_MH:-$HERE/build/mh}"
DL="$DEST/_downloads"
mkdir -p "$DL" "$DEST/mpfb" "$DEST/assets"

fetch() {  # url file sha256
  if [ ! -f "$DL/$2" ] || ! echo "$3  $DL/$2" | sha256sum -c --status; then
    echo "downloading $2"
    curl -fL --retry 3 -o "$DL/$2" "$1"
  fi
  echo "$3  $DL/$2" | sha256sum -c
}

fetch "https://extensions.blender.org/download/sha256:c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad/add-on-mpfb-v2.0.18.zip" \
      mpfb-2.0.18.zip c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad
fetch "https://files2.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip" \
      makehuman_system_assets_cc0.zip b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107

(cd "$DEST/mpfb" && unzip -q -o "$DL/mpfb-2.0.18.zip" 'data/*')
(cd "$DEST/assets" && unzip -q -o "$DL/makehuman_system_assets_cc0.zip")
echo "MakeHuman data ready in $DEST"
