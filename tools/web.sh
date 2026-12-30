#!/bin/sh
# Rebuilds what the page in web/ loads: the library for browsers and the word models, as base64.
set -e
cd "$(dirname "$0")/.."; t=$(mktemp)
(cd blood; blood build tez --release --target wasm32-unknown --emit cdylib -o "$t")
base64 -w0 "$t" > web/tez.wasm.txt
for f in python/tez_indic/data/morph/*.tezm; do base64 -w0 "$f" > "web/models/$(basename "$f" .tezm).txt"; done
