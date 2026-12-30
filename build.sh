#!/bin/sh
# Builds the program and the library that the Python package loads.
set -e
# any 64-bit PC since about 2009; newer ones gain little here
export BLOOD_CPU=${BLOOD_CPU:-x86-64-v2}
cd "$(dirname "$0")/blood"
mkdir -p ../bin
blood build --release -o ../bin/tez
blood build tez --release --emit cdylib --emit-header ../bin/tez.h -o ../python/tez_indic/libtez.so
cd ..
clang-18 -O2 -shared -fPIC -fvisibility=hidden tools/call/call.c -o python/tez_indic/_call.abi3.so
