set -euo pipefail
test "$(wc -l <logs/benchmark.log)" = 130
test -s records/bench.sha256
python3 -IB doc/ledger.py | tee logs/ledger.log
python3 -IB doc/results.py | tee logs/results.log
python3 -IB doc/close.py | tee logs/disposition.log
python3 -IB doc/offline.py | tee logs/offline.log
