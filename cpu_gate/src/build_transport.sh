set -eu
python3 -IB src/make_lang.py >bin/names.hpp
g++ -O3 -fPIC -shared -std=c++20 -Wall -Wextra -Werror -Ibin src/transport.cpp -o bin/channel.so
