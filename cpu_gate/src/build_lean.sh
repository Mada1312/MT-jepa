set -euo pipefail
home=$(cat bin/tmp/lean-root)
sed '/^def main :/,$d' ../phase3/cert/Kernel.lean > bin/Compiled.lean
cat src/driver.lean >> bin/Compiled.lean
"$home"/bin/lean -j1 -s32768 -c bin/Compiled.c bin/Compiled.lean
gcc -w -O3 -DNDEBUG -I"$home/include" bin/Compiled.c -L"$home/lib/lean" -Wl,-rpath,"$home/lib/lean" -lleanshared -o bin/compiled
sha256sum bin/Compiled.lean bin/Compiled.c bin/compiled
ulimit -s 32768
LEAN_NUM_THREADS=1 bin/compiled "$home" </dev/null
