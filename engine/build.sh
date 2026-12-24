#!/usr/bin/env bash
# compiles the renderer for this machine (about 80 s); run again after editing lumen.ispc, lumen.cpp or shared.h
set -e
cd "$(dirname "$0")"
ISPC="${ISPC:-$(command -v ispc || ls ../tools/ispc-*/bin/ispc 2>/dev/null | head -1)}"
[ -x "$ISPC" ] || { echo "ispc not found: run ./setup.sh"; exit 1; }
TARGET="${LUMEN_TARGET:-$(grep -q avx512dq /proc/cpuinfo && echo avx512skx-x16 || echo avx2-i32x8)}"
"$ISPC" lumen.ispc -o lumen_ispc.o -h lumen_ispc.h --target="$TARGET" --arch=x86-64 -O3 --opt=fast-math --math-lib=fast --pic --woff
g++ -O3 -march=x86-64-v3 -ffast-math -fPIC -shared -std=c++17 -o liblumen_new.so lumen.cpp lumen_ispc.o
mv liblumen_new.so liblumen.so
echo "renderer built ($TARGET)"
