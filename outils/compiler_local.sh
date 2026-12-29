#!/bin/sh
# Compile FB_Treuil pour Linux afin de lancer les essais sans TwinCAT.
# Demande node, g++ et STruC++ (https://github.com/Autonomy-Logic/STruCpp), déjà construit.
# Usage : STRUCPP=/chemin/vers/STruCpp sh outils/compiler_local.sh
set -e
cd "$(dirname "$0")"
TMP=$(mktemp -d)
{ cat ../automate/FB_Treuil.st; printf 'PROGRAM main\nVAR fb : FB_Treuil; END_VAR\nfb();\nEND_PROGRAM\n'; } > "$TMP/tout.st"
node "$STRUCPP/dist/node/cli.js" "$TMP/tout.st" -o "$TMP/tout.cpp"
g++ -std=c++17 -O2 -shared -fPIC -I"$STRUCPP/src/runtime/include" -I"$TMP" pont.cpp "$TMP/tout.cpp" -o pont.so
rm -r "$TMP"
echo "outils/pont.so prêt : lancer python3 -m pytest -v"
