#!/usr/bin/env bash
# compiles the renderer (about 90 s); run again after editing lumen.ispc or lumen.cpp
set -e
cd "$(dirname "$0")"
ISPC="${ISPC:-$(command -v ispc || ls ../tools/ispc-*/bin/ispc 2>/dev/null | head -1)}"
[ -x "$ISPC" ] || { echo "ispc not found: run ./setup.sh"; exit 1; }
"$ISPC" lumen.ispc -o lumen_ispc.o -h lumen_ispc.h --target=avx2-i32x8,avx512skx-x16 --arch=x86-64 -O3 --opt=fast-math --math-lib=fast --pic --woff
g++ -O3 -march=x86-64-v3 -ffast-math -fPIC -shared -std=c++17 -o liblumen_new.so lumen.cpp lumen_ispc.o lumen_ispc_avx2.o lumen_ispc_avx512skx.o
mv liblumen_new.so liblumen.so
echo "renderer built"
