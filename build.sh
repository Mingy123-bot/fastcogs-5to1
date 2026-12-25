#!/bin/sh
# ./build.sh  ->  verifies the 5:1 gear set, exports sun.stl + planet.stl, and (when the
# original FAST-Cogs 3mf is present locally) writes parts/fastcogs-5to1.3mf + _pip.stl
set -e
cd "$(dirname "$0")"
S="npx -y sculta-3d"
SRC="${FASTCOGS_3MF:-$HOME/.hermes/cache/documents/native-inputs/f6ce3c75db06d9e88c0d09efc0e86bedcfa594024fd544238c9c68f013398b41/doc_7a3854673c52_FAST-CogsPlanetaryGearsFidgetSpinner.3mf}"
mkdir -p parts

# 1. verification model: 48T ring + 12T sun + 3 x 18T crowned planets.  --strict aborts on any
#    clearance failure, and the 6-pose conjugate sweep proves 5:1 (sun 5x carrier).
$S eval --scene --strict verify.sculta

# 2. the two new meshes (the ring comes from the 3mf itself)
grep -v '^clearance' verify.sculta > /tmp/_fc.sculta
{ cat /tmp/_fc.sculta
  echo 'del("ring"); del("planet1"); del("planet2"); del("planet3"); sun = sun | align_z0(0)'
} > /tmp/_fc_sun.sculta
$S eval --scene --strict --out parts/sun.stl /tmp/_fc_sun.sculta | tail -1

{ sed '/^planet[123] = /d' /tmp/_fc.sculta
  echo 'del("ring"); del("sun"); planet1 = _pl | align_z0(0)'
} > /tmp/_fc_pl.sculta
$S eval --scene --strict --out parts/planet.stl /tmp/_fc_pl.sculta | tail -1

# 2b. output knob (separate part): verify against reference solids, export in print pose
$S eval --scene --strict carrier.sculta | grep -E '^(OK|ERR)|clearance'
grep -v '^clearance' carrier.sculta > /tmp/_fc_car.sculta
{ sed '/^carrier_print = /d' /tmp/_fc_car.sculta
  echo 'del("frame"); del("sun"); del("planet0"); del("planet1"); del("planet2")'
  echo 'carrier_print = carrier | rot(180,0,0) | align_z0(0)'
  echo 'del("carrier")'
} > /tmp/_fc_car_print.sculta
$S eval --scene --strict --out parts/output_carrier.stl /tmp/_fc_car_print.sculta | tail -1

# 3. assemble the modified 3mf (needs the user's own copy of the original 3mf)
if [ -f "$SRC" ]; then
  FASTCOGS_3MF="$SRC" python3 assemble.py
  python3 render.py 2>/dev/null || echo "render skipped (needs PIL)"
else
  echo "fastcogs: original 3mf not found at $SRC - skipping assemble"
fi
