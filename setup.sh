#!/usr/bin/env bash
# one-time setup on a fresh Linux machine (x86-64 with AVX2): libraries, fonts, compiler, renderer
set -e
cd "$(dirname "$0")"
for p in ffmpeg g++ curl fc-cache; do command -v $p >/dev/null || { echo "missing: $p (apt-get install ffmpeg g++ curl fontconfig libcairo2)"; exit 1; }; done
python3 -m pip install -q -r requirements.txt --break-system-packages 2>/dev/null || python3 -m pip install -q -r requirements.txt
mkdir -p ~/.fonts && cp fonts/*.ttf ~/.fonts/ && fc-cache -f
if ! command -v ispc >/dev/null && ! ls tools/ispc-*/bin/ispc >/dev/null 2>&1; then
  mkdir -p tools && curl -sSL --fail https://github.com/ispc/ispc/releases/download/v1.26.0/ispc-v1.26.0-linux.tar.gz | tar xz -C tools
fi
bash engine/build.sh
g++ -O3 -march=x86-64-v3 -ffast-math -fopenmp -fPIC -shared -std=c++17 -o checks/libgeomq.so checks/geomq.cpp
echo "ready. Try: python3 engine/film.py sheet test.jpg 640 3 30 78 140"
