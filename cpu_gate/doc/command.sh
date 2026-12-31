#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum --quiet -c FILES.sha256
echo "All evidence package files match"
cd cpu_gate
sha256sum --quiet -c records/freeze.sha256
sha256sum --quiet -c records/pre.sha256
(cd ../phase3 && sha256sum --quiet -c weights.sha256)
echo "Timed sources, ten terminal checkpoints, binaries and plan verified"
python3 -IB doc/recount.py
