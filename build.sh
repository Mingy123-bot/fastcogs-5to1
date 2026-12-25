#!/bin/sh
# Usage: ./build.sh   -> planetary.glb, preview.png, blueprint.svg, parts/planetary_pip.stl
set -e
cd "$(dirname "$0")"
S="npx -y sculta-3d"
mkdir -p parts

# full assembly: GLB + 4-view PNG + dimensioned SVG blueprint.
# Every clearance() query in the source runs here; any INTERSECTING aborts (--strict).
$S eval --scene --strict --out planetary.glb --render preview.png --view quad --draw blueprint.svg planetary.sculta

# single print-in-place STL: all 6 bodies in their printed positions, already on the bed
$S eval --scene --strict --out parts/planetary_pip.stl planetary.sculta | tail -8
