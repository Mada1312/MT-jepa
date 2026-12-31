set -eu
(cd ../phase3; sha256sum -c --quiet weights.sha256; sha256sum -c --quiet freeze.sha256)
sha256sum src/* bin/{compiled,Compiled.lean,names.hpp,*.so} ../phase3/weights/*/168.npz ../phase3/{runtime/*.py,cert/Kernel.lean,frozen/conventional.py} records/{pre.sha256,schedule.json,dev.json,final.json,machine.json} planning.md > records/freeze.sha256
sha256sum records/freeze.sha256
