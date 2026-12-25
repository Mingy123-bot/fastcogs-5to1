# fastcogs-5to1 — the FAST-Cogs planetary fidget 3mf, modified from 3:1 to **5:1**

Source: `FAST-CogsPlanetaryGearsFidgetSpinner.3mf` ("Planetary Gears Finger Fidget Spinners"
by G-Man Projects) — 48T internal ring + 24T sun + **6 × 12T planets**, 24 DP, 12 mm tall,
parts pre-laid on the plate in their working positions (print-in-place), ratio
`1 + 48/24 = 3.000 : 1`.

This repo holds the **modification**: the frame (the big knurled 6-arm spiral ring, the 3mf's
own mesh) is untouched; the gears are replaced so the reduction is 5:1.

```
ratio = 1 + Zr/Zs = 1 + 48/12 = 5.000 : 1        ring fixed, sun in, planets orbit out
24 DP (m = 1.05833):  sun 12T  ·  planet 18T  ·  ring 48T (unchanged frame)
assembly: Zr = Zs + 2·Zp -> 48 = 12 + 2·18 ;  (Zs+Zp)/3 = 10 and Zr/3 = 16, both integer
```

## What changed vs the 3mf

| part | 3mf (3:1) | this (5:1) |
|---|---|---|
| frame (48T ring + spiral grip) | — | **unchanged mesh** |
| sun | 24T, Ø17–20 splined finger bore | **12T**, Ø14.7, solid body + input knob |
| planets | 6 × 12T, 10-lobe socket, crowned, mid bulge | **3 × 18T**, Ø6 bore, same crown + bulge |
| planets' positions | 30° + 60°k | 30° / 150° / 270° (three of the original six) |
| ratio | 3.000 : 1 | **5.000 : 1** |

**Why 3 planets, not 6.** For a ring-fixed stage `ratio = 1 + Zr/Zs` and `Zr = Zs + 2·Zp`, so
`ratio = 2 + 2·Zp/Zs`: 5:1 needs `Zp = 1.5·Zs`. Six (or five) equally spaced planets need
their pitch circles not to overlap, `2·C·sin(π/N) > Zp·m` → `Zp < Zs`, which caps 6 planets
below 4:1. Three planets satisfy `(Zs+Zp)/3` integer, so 3 it is.

**Why the finger hole is gone.** The 3mf's sun is a ring around a Ø17–20 splined finger hole;
a 12T sun at 24 DP only reaches Ø14.7 with a root Ø10.1 — no room. The sun is now a plain 12T
gear with a Ø6 bore (pinch it, or fit it on a pin). Keeping the finger hole means keeping the
24T sun, which forces a 96T ring (4 × 36T planets, frame ~2× bigger) — not done here.

## Input knob + output knob

**Input knob** (fused to the sun, printed with the spinner): Ø11 × 11 mm on the sun's top face,
12 grip grooves, flat top. It has to stay under Ø11.8 — the planets' top tooth bands come within
6.08 mm of the sun's centre, so a wider knob collides with them. The sun is **solid from the
bed up** (no centre bore): the earlier Ø6 bore was blind under the knob, so the knob had to
bridge it; filling it in removes the bridge.

**Output knob** (`carrier.sculta`, **printed separately**, drops on top): the whole ring is the
knob you hold — r 10 … 30 (Ø60), 6 mm tall (z 12 … 18), 48 grip flutes, a pointer groove on the
top face.
- **centre hole Ø20 left empty** for the input knob (Ø11 → 4.5 mm all round); the knob stands
  5 mm proud of the ring, so you pinch it through the hole.
- **3 pins Ø5.8 × 6.2** drop into the planets' Ø6 bores at r 15.875, angles 33.75 / 153.75 /
  273.75 (the 3mf's planet positions) → 0.10 mm clearance (0.2 before, too sloppy).
- underside **relieved 0.7** over each planet (r 11.5 pocket) so the spinning planets don't rub;
  the ring itself rests on the **fixed frame's top face** (r 24.35 … 30) — that is the only
  sliding contact, i.e. a printed thrust seat.
- print pose = flipped (ring on the bed, pins up); `parts/output_carrier.stl` and the 3mf
  object `output` (laid beside the spinner on the plate) are already in that pose.

Checked in `carrier.sculta` (assembly pose, reference solids): carrier↔frame **CONTACT**
(thrust seat, by design), carrier↔sun **CLEAR 2.64** (reference sun is a plain Ø14.7 disc; over
the real knob it is 4.5), carrier↔planets **CLEAR 0.10** (pins in the bores, 0.7 under the ring).

## Tooth form + the planet lock (measured from the 3mf meshes)

- 24 DP, 20° pressure angle, addendum **0.95 m**, dedendum **1.15 m** (the 3mf's ring: tip
  r 24.41, root r 26.50, pitch 25.4; its planets: tip 7.34, root 5.25). The 3mf's own
  ring↔planet clearance, measured on its assembled meshes, is **0.077** (ring↔planet) and
  **0.084** (sun↔planet) — so its "zero backlash" is really ~0.08 mm of built-in clearance.
- **All three gears have the same z skeleton** (measured slice by slice):
  - meshing **teeth only in the bands** z 1.0–2.2 and 9.8–11.0 (in print coords; the 3mf's
    |mesh z| 4.2–5.0), chamfered down to the root at z 3.0 / 9.0 and to the pitch radius at
    the rims (z 0 / 12);
  - a **revolved mid profile** between the bands that locks the planets:
    | part | mid plane (z 6) | bead at z 4.0 / 8.0 |
    |---|---|---|
    | frame (48T ring, 3mf mesh) | bore 25.458 | bore **24.598** (protruding inward) |
    | planet 18T | **bulge** r 9.483 | valley r 8.624 |
    | sun 12T | valley r 6.292 | bead **7.151** |
    The planet's bulge reaches r 25.358 from the ring axis while the ring's bead sits at
    r 24.598: the planet is 0.76 mm wider than the bead opening, so it **cannot move axially**
    and cannot fall out radially; the sun's bead (7.151) is 0.86 wider than its valley and
    rides in the planets' valley (C − 8.624 = 7.251 → 0.10 clearance), locking the sun too.
    A planet would have to grow 0.76 mm taller to escape → **it is trapped**.
- the planet's bulge/valley profile is the frame's measured bore minus C minus 0.10
  (z 6.0: 9.483, 5.5: 9.436, 5.0: 9.289, 4.5: 9.023, 4.0: 8.624, 3.0–4.0: 8.624).
- **clearance**: new sun BL = 0, planet BL = 0.175 (so the planet's 0.175 tooth thinning is
  split between both meshes, like the 3mf's own ~0.08 mm) → ring↔planet **0.089**,
  sun↔planet **0.082** at the tooth bands (vs 0.115 / 0.234 before — the old model was 1.5×
  and 3× looser and had no mid bulge, which is why the planets fell out and the sun rattled).
- **measured play**: the sun slides **0.094 mm off-centre (0.19 mm diameter)** at the tooth
  band and 0.122 mm at the mid bead before a tooth touches (the old model had ~2 mm).
- **phase**: the ring's tooth centres are at 3.75° + k·7.5° about the ring's centre (which sits
  at (0, −0.503) in the frame's mesh frame — the 3mf's own sun is placed 0.5 mm off the mesh
  origin because that *is* the ring centre). Sun and planets are rotated +3.75° and each
  planet is phased `180 + 180/Zp + θ` to suit its angle.

## Build / verify

```
FASTCOGS_3MF=/path/to/FAST-CogsPlanetaryGearsFidgetSpinner.3mf ./build.sh
```

1. `verify.sculta` — the whole 5:1 gear set modelled in Sculta (48T ring rebuilt from the
   3mf's measured bore profile, 12T sun, 3 × 18T planets with the mid bulge): `--strict`
   eval, 70 `clearance()` queries, plus a **6-pose conjugate sweep** at 5:1 (sun `5ψ`, planets
   orbit `ψ`, planet spin `−4ψ·Zs/Zp`): all CLEAR, min 0.070, median 0.081.
2. exports `parts/sun.stl` and `parts/planet.stl` (the new meshes).
3. `assemble.py` — reads the user's own copy of the 3mf, keeps its frame mesh, writes
   `parts/fastcogs-5to1.3mf` (6 objects: frame, sun+input knob, 3 planets in place; the output
   knob laid beside them on the plate) and `parts/fastcogs-5to1_pip.stl`, then checks the
   **mesh-level** gaps by slicing:
   z 0.6 / 1.3 / 10.7 → frame↔planet **0.089**, sun↔planet **0.082**; z 4.6 / 6.75 →
   frame↔planet **0.11**, sun↔planet **0.10** (the bulge riding in the ring groove);
   z 3.5 → 0.50 / 0.53; then the **play** measure (sun pushed off-centre until a tooth
   touches) → 0.094 mm (0.19 mm diameter).
4. `render.py` — `preview.png` (assembled), `preview_plate.png` (plate layout),
   `parts/slice_z1.5.png` / `slice_z6.png` (cross-sections of the real meshes).

## Mesh checks (in assemble.py, fail the build)

`check_stl.py`'s `nonmanifold=0` does not catch a disconnected shell: a stray cut left the sun
with 0.5 mm of empty space at z 22.0–22.5 and a floating cap on top, which the slicer reported
as "empty layers between 22 and 23". `assemble.py` now counts shells per part (must be 1) and
scans every 0.05 mm for empty slices — both printed, both gate the build.

## Files

| file | what |
|---|---|
| `verify.sculta` | Sculta model of the 5:1 gear set (with the input knob) + clearance/sweep checks |
| `carrier.sculta` | output knob (ring + 3 pins) + reference solids + fit checks |
| `assemble.py` | mesh surgery: 3mf frame + new sun/planets → 3mf + STL + slice checks |
| `render.py` | iso + cross-section PNGs |
| `build.sh` | runs all of the above |

The original 3mf's mesh is **not** in this repo (its licence does not allow redistribution) —
`parts/` is gitignored and everything rebuilds from your own copy of the 3mf.
