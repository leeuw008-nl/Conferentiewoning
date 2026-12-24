#!/usr/bin/env bash
# Opleveren: optimaliseer het ruwe GLB tot drie varianten (zoals bij Ommerschans).
#
#   standaard : geen extensies (werkt in elke glTF-lezer); hoekpunten samengevoegd, opgeschoond,
#               vertex-cache-volgorde geoptimaliseerd
#   meshopt   : + EXT_meshopt_compression en KHR_mesh_quantization (kleinst; three.js, Babylon.js,
#               Unity glTFast, model-viewer)
#   draco     : + KHR_draco_mesh_compression (breed ondersteund; o.a. model-viewer, three.js met DRACOLoader)
#
# Plus ruimtes.json (alle Ruimte_-nodes met naam, functie, oppervlak en vloerpolygoon).
#
# Gebruik:  scripts/optimaliseer.sh [ruw.glb]
# Vereist:  (cd tools && npm install)
set -euo pipefail
cd "$(dirname "$0")/.."

IN="${1:-output/sterkamp_ruw.glb}"
OUT=output/oplevering
NAAM=conferentiewoning_sterkamp_nr115
T=tools/node_modules/.bin/gltf-transform
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$OUT"

# positie-precisie 16 bit over het model (~1,5 mm bij 100 m); normalen 10 bit
Q=(--quantize-position 16 --quantize-normal 10 --quantize-texcoord 14)

$T weld    "$IN"          "$TMP/1.glb"
$T dedup   "$TMP/1.glb"   "$TMP/2.glb"
$T prune   "$TMP/2.glb"   "$TMP/3.glb" --keep-leaves true   # lege Ruimte_-nodes behouden
$T reorder "$TMP/3.glb"   "$OUT/$NAAM.glb"
$T meshopt "$OUT/$NAAM.glb" "$OUT/${NAAM}_meshopt.glb" --level medium "${Q[@]}"
$T draco   "$OUT/$NAAM.glb" "$OUT/${NAAM}_draco.glb" "${Q[@]}"

.venv/bin/python scripts/ruimtes.py "$OUT/$NAAM.glb" "$OUT/ruimtes.json"
ls -l "$OUT"
