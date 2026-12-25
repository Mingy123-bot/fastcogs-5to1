# fastcogs-5to1 — FAST-Cogs-style planetary fidget, 4 planets, **5:1**, 24 DP, print-in-place

The reference (`FAST-CogsPlanetaryGearsFidgetSpinner.3mf`) is 48T ring / 24T sun / **6 × 12T
planets** at 24 DP → 3.000:1. This is the same design language (24 DP, no floor, gears straight
on the bed, knurled frame = the fixed ring, no supports, one print) built for **5:1**.

**Why 4 planets and not 6:** for a ring-fixed single stage `ratio = 1 + Zr/Zs` and
`Zr = Zs + 2·Zp`, so `ratio = 2 + 2·Zp/Zs`. Six equally spaced planets need their pitch
circles not to overlap: `2·C·sin(30°) > Zp·m` with `C = m(Zs+Zp)/2` → **`Zp < Zs`**, which caps
6 planets at **below 4:1**. 5:1 needs `Zp = 1.5·Zs` — impossible for six, or five (5 planets
fail by 0.03·Zs), for any module. Four planets fit (`Zp = 1.5·Zs` requires `Zt ≥ 8`), so:

```
ratio = 1 + Zr/Zs = 1 + 64/16 = 5.000 : 1     (ring fixed, sun in, carrier out)
24 DP (m = 1.05833):  sun 16T  ·  planet 24T x4  ·  ring 64T
assembly: Zr = Zs + 2·Zp -> 64 = 16 + 48 ;  (Zs+Zp)/4 = 10 and Zr/4 = 16, both integer
```

```
./build.sh
```

Requires only `npx -y sculta-3d`. Outputs:

| file | what |
|---|---|
| `planetary.sculta` | parametric source (mm, Z-up, bed = z 0) |
| `parts/planetary_pip.stl` | the print — all 7 bodies in place, **Ø83.7 × 20.4 mm** |
| `planetary.glb` | assembly with materials |
| `preview.png` / `blueprint.svg` | renders |

## Gear data (verified, not eyeballed)

- module **`m = 25.4/24 = 1.05833`** (24 DP — the FAST-Cogs module), pressure angle 20°,
  **5.0 mm face** (chunky like the reference), 4 planets at 90°
- backlash `BL = 0.25` → 0.25 mm per mesh; tip widths: sun 0.42, planet 0.49, ring 0.65 mm
- centre distance 21.167 mm; planets clear each other by 2.59 mm (they would have collided
  at 6 or 5 planets, see above)
- involute flanks from the base circle; radial shank below it (16T and 24T are below 17T only
  for the 16T sun, which gets the shank)

## Z stack (mm) — no floor, no supports

| z | part | note |
|---|---|---|
| 0 … 5.0 | sun, 4 planets | **on the bed**: bed footprint = the full gear disc |
| 0 … 5.4 | ring (64T internal), part of the frame | ring teeth printed from z 0 too |
| 0 … 7.4 | 4 pins, part of the carrier | stand on the bed inside the planet bores |
| 5.8 … 8.0 | **carrier bars**: 4 straight rectangles (5 wide), planet pad to planet pad | square outline, first layer only |
| 6.4 … 8.0 | carrier **web plate**: the square fills in, hole = the cone void | 1 mm below the pads' top |
| 6.4 … 14.0 | **output knob**: Ø19, 12 grooves, on the same 45° cone | cone `r + z = 15.9` |
| 0 … 9.6 | frame: 48-flute knurl, 64T internal gear, plain bore above the teeth | no lip, no notch |
| → 20.4 | sun shaft Ø8 → Ø12 knob (10 flutes) | **input** knob, pokes out of the carrier bore |

**Nothing needs support.** Every wall is vertical except 45° cones (the sun's knob and the cone
under the output knob), and every part starts on the bed:

- **Gears on the bed** — sun, planets and ring teeth all start at z 0 (the FAST-Cogs trick:
  no floor, so no gear bottom is printed over air).
- **Carrier** = 4 straight bars + square web plate + grooved knob, all on one 45° cone. First
  layer = four 5 mm bars pad-to-pad (square outline), 139 mm² including pads and pins. At
  z 6.4 the square fills in as a plate and the knob's ring starts at the same height, so the
  wide part is a hole inside the square; plate and knob share the cone void `r + z = 15.9`,
  whose radius at z 6.4 equals the knob's radius (9.5), closing at the bore at z 11.6.
- **Sun retention**: Ø8.6 centre bore takes the Ø8 shaft; the Ø12 knob (cone r 4→6) cannot
  pass it. **Planet retention**: 45° shoulder in the planet bore (r 5→4) over the pin's Ø9.4 head.
- Grip the knurled frame, turn the **Ø12 grey knob** (sun, in) — the **orange Ø19 grooved knob**
  (carrier, out) turns 5× slower: 5 turns in = 1 turn out.

**Trade-offs of the FAST-Cogs layout kept here:** the carrier no longer reaches the frame, so
nothing holds the train *into* the frame (lift the knob and the sun + planets come out), and
the carrier rests on the gear tops after the drop (a little drag on the sun).

## Verification (run by ./build.sh, printed by the tool)

- `WT=ok NM=0` on all 7 bodies (watertight, 0 non-manifold)
- static clearances (99 queries, all `CLEAR`): frame↔carrier **6.94** (carrier never touches the frame),
  frame↔planets **0.233**, carrier↔sun **0.295** (shaft in the centre bore), carrier↔planets
  **0.279** (pin head in the planet's bore shoulder), sun↔planets **0.238**, planet↔planet
  **2.59**, planet1↔planet3 **14.99**
- **kinematic check**: 6 carrier angles over one ring pitch with `sun = 5ψ`, `carrier = ψ`,
  planet spin `−4ψ·Zs/Zp` + ψ; 13 clearances per pose: **78/78 CLEAR**, min **0.231 mm**
- **retention probes** (in-source; empty = build fails): planet down 3 mm → caught by the pin
  head; sun down 3 mm → knob cone in the centre bore; sun up 2 mm → carrier web plate. All hit.
- layer probes: z 5.9 → 4 bars + pads + pins 139 mm²; z 7.0 → square plate with cone hole
  213 mm²; z 9.0 → knob wall 25 mm²; z 13.9 → top face Ø18.9, 43 mm²
- exported STL: 25 566 tris, 0 non-manifold edges, min z = 0.00, 28.8 cm³ (Ø83.7 × 20.4)

## How to print

- **0.4 mm nozzle, 0.2 mm layers**, 3–4 walls, 20–30 % infill, **supports OFF**, no brim.
  PLA or PETG. Tightest clearance 0.23 mm ≈ half a 0.4 line — if anything welds, 0.16 mm layers.
- Print in the exported orientation (knurl + gear faces on the bed, knobs up). Do not rotate.
- Let it cool, then turn the input knob.

## Deliberate approximations

- Hand-turned fidget, not a torque transmission: no bearings, no thrust washers, 0.25 mm
  printed-polymer backlash, planets float 0.24 mm radially on their pins.
- Teeth are involute flanks truncated to a flat tip, no root fillet, no profile shift.
- 4 planets instead of the reference's 6 — the ratio forces it (see the top of this file).
- Frame OD is 84 mm (a 64T ring at 24 DP) vs the reference's 67 mm (48T); a 3-planet 5:1 in
  the exact reference frame would be 12T/18T/48T at 24 DP, but its 12T sun tips are 0.37 mm.
