#!/usr/bin/env bash
# Install MPFB2 (MakeHuman for Blender, GPL-3.0) from the Blender extensions platform, checksum-verified,
# plus the MakeHuman CC0 asset packs it needs (skins, clothes, hair, eyes) and the visemes01 / faceunits01
# target packs used for lip-sync. Idempotent. Run after install_blender.sh.
set -euo pipefail
MPFB_URL="https://extensions.blender.org/download/sha256:c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad/add-on-mpfb-v2.0.18.zip"
MPFB_SHA="c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad"
PACKS=(
  "asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip"
  "asset_packs/skins01/skins01_cc0.zip"
  "functional/visemes01.zip"
  "functional/faceunits01.zip"
)
DL=/opt/ext
mkdir -p "$DL/mpfb" "$DL/mh_assets"
if [ ! -f "$DL/mpfb/mpfb.zip" ]; then
  curl -fsSL -o "$DL/mpfb/mpfb.zip" "$MPFB_URL"
fi
echo "$MPFB_SHA  $DL/mpfb/mpfb.zip" | sha256sum -c -
for p in "${PACKS[@]}"; do
  f="$DL/mh_assets/$(basename "$p")"
  [ -f "$f" ] || curl -fsSL -o "$f" "https://files.makehumancommunity.org/$p"
done
blender -b --factory-startup --command extension install-file -r user_default -e "$DL/mpfb/mpfb.zip" >/dev/null
cat > "$DL/mpfb_install_packs.py" <<'EOF'
import glob, os, zipfile
from bl_ext.user_default.mpfb.services import AssetService, LocationService
d = LocationService.get_user_data()
for z in sorted(glob.glob("/opt/ext/mh_assets/*.zip")):
    with zipfile.ZipFile(z) as zf:
        zf.extractall(d)
AssetService.update_all_asset_lists()
print("MPFB assets in", d, {k: len(os.listdir(os.path.join(d, k))) for k in ("skins", "clothes", "hair") if os.path.isdir(os.path.join(d, k))})
EOF
blender -b --python-exit-code 1 -P "$DL/mpfb_install_packs.py" 2>&1 | grep "MPFB assets"
