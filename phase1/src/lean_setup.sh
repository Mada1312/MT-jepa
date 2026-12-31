#!/usr/bin/env bash
set -euo pipefail
tarball=$1
printf '%s  %s\n' 47bf4bbd78f70c2e9670598ab7124d92b6efb7330ff33e5fbb4030f6fd72e4e4 "$tarball" | sha256sum -c -
p=$(mktemp -d /tmp/gln_v3_depth.XXXXXXXX)
printf '%s\n' "$p" > tmp/lean-root
tar --zstd -xf "$tarball" -C "$p" --strip-components=1 --exclude='*.a' --exclude='*.ilean' --exclude='*/src/*' --no-same-owner
"$p/bin/lean" --version
sha256sum "$p/bin/lean"
du -sh "$p"
