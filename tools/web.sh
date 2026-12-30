#!/bin/sh
# Rebuilds what the pages in files/ and web/public/ load: the library for browsers and the word models, as base64.
set -e
cd "$(dirname "$0")/.."; t=$(mktemp)
(cd blood; blood build tez --release --target wasm32-unknown --emit cdylib -o "$t")
base64 -w0 "$t" > files/tez.wasm.txt
cp files/tez.wasm.txt web/public/
for f in python/tez_indic/data/morph/*.tezm; do base64 -w0 "$f" > "files/models/$(basename "$f" .tezm).txt"; done
