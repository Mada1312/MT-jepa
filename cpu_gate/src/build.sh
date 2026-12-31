set -eu
for unit in model search;do
  g++ -O3 -std=c++20 -march=native -ffp-contract=off -fPIC -shared -Wall -Wextra -Werror "src/$unit.cpp" -o "bin/$unit.so"
done
