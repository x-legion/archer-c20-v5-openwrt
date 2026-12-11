#!/usr/bin/env bash
# Reproduce the 25.12.6 Fast or Flux image with the official Image Builder.
set -euo pipefail

EDITION="${1:?usage: build-image.sh fast|flux}"
VER=25.12.6
IB="openwrt-imagebuilder-${VER}-ramips-mt76x8.Linux-x86_64.tar.zst"
URL="https://downloads.openwrt.org/releases/${VER}/targets/ramips/mt76x8/${IB}"
SHA=7f26c50440cadd83362c444778f80f4a214ee76f3c192ef85ef074f2c56d89ec

command -v curl tar zstd sha256sum make >/dev/null
curl -fLO "$URL"
echo "${SHA} *${IB}" | sha256sum -c -
tar --zstd -xf "$IB"
cd "openwrt-imagebuilder-${VER}-ramips-mt76x8.Linux-x86_64"
mkdir -p tmp

case "$EDITION" in
  fast)
    PACKAGES='luci-ssl'
    FILES="$(dirname "$0")/files"
    ;;
  flux)
    # Add the signed Flux feed first:
    #   wget -O keys/flux.pem https://ipankajkumar93.github.io/flux/keys/flux.pem
    #   echo "https://ipankajkumar93.github.io/flux/apk/packages.adb" >> repositories
    PACKAGES='flux-full luci-base'
    FILES="$(dirname "$0")/files-flux"
    ;;
  *) echo "unknown edition: $EDITION" >&2; exit 2 ;;
esac

make image \
  PROFILE=tplink_archer-c20-v5 \
  PACKAGES="$PACKAGES" \
  DISABLED_SERVICES='urngd' \
  FILES="$FILES" \
  EXTRA_IMAGE_NAME="c20v5-${EDITION}"
