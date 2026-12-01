#!/usr/bin/env bash
# Install the official Blender build (checksum-verified) plus Mesa software rendering so EEVEE
# also works on a machine without a GPU. Idempotent. Usage: sudo bash film3d/tools/install_blender.sh [5.3.0]
set -euo pipefail
VER="${1:-5.3.0}"
SERIES="${VER%.*}"
DEST=/opt/blender-${VER}-linux-x64
if [ ! -x "$DEST/blender" ]; then
  tmp=$(mktemp -d)
  curl -fsSL -o "$tmp/blender.tar.xz" "https://download.blender.org/release/Blender${SERIES}/blender-${VER}-linux-x64.tar.xz"
  curl -fsSL -o "$tmp/sums" "https://download.blender.org/release/Blender${SERIES}/blender-${VER}.sha256"
  (cd "$tmp" && grep "blender-${VER}-linux-x64.tar.xz" sums | sed "s#blender-${VER}-linux-x64.tar.xz#blender.tar.xz#" | sha256sum -c -)
  tar -xf "$tmp/blender.tar.xz" -C /opt
  rm -rf "$tmp"
fi
ln -sf "$DEST/blender" /usr/local/bin/blender
if command -v apt-get >/dev/null; then
  DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libegl1 libgl1 libegl-mesa0 libgl1-mesa-dri libgles2 \
    mesa-vulkan-drivers libxkbcommon0 libsm6 libxi6 libxrender1 libxxf86vm1 libxfixes3 >/dev/null
fi
blender --version | head -1
