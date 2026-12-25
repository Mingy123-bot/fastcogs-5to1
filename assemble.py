#!/usr/bin/env python3
"""Assemble the 5:1 FAST-Cogs 3mf: the 3mf's own frame mesh + our 12T sun + 3 x 18T planets
at r = C, 30/150/270 deg, phased to the frame's ring teeth (ring tooth centres measured at
3.75 deg + k*7.5 about the ring centre, which is at (0, -0.503) in the frame's mesh frame).

Writes parts/fastcogs-5to1.3mf (5 objects, print-in-place layout) and
parts/fastcogs-5to1_pip.stl (the same assembly as one mesh), then checks the mesh-level
clearances by slicing."""
import zipfile, re, struct, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_3MF = os.environ.get("FASTCOGS_3MF", os.path.expanduser(
    "~/.hermes/cache/documents/native-inputs/"
    "f6ce3c75db06d9e88c0d09efc0e86bedcfa594024fd544238c9c68f013398b41/"
    "doc_7a3854673c52_FAST-CogsPlanetaryGearsFidgetSpinner.3mf"))

M = 25.4 / 24.0
ZS, ZP, ZR = 12, 18, 48
C = M * (ZS + ZP) / 2           # 15.875
PP = 180.0 + 180.0 / ZP         # planet phase for a planet at angle 0
RING_CENTRE = (0.0, -0.503)     # ring centre in the frame mesh frame
RING_PHASE = 3.75               # ring tooth centre offset (deg), measured from the mesh
PLANET_ANGLES = [30.0, 150.0, 270.0]
PLATE = (90.0, 89.497)          # where the ring centre sits on the plate
OUT_PLATE = (160.0, 89.5)       # output knob, printed separately, beside the spinner


def load_3mf_mesh(zf, path):
    s = zf.read(path).decode()
    vs = re.search(r"<vertices>(.*?)</vertices>", s, re.S).group(1)
    V = [(float(a), float(b), float(c)) for a, b, c in
         re.findall(r'<vertex x="([-\d.eE]+)" y="([-\d.eE]+)" z="([-\d.eE]+)"', vs)]
    ts = re.search(r"<triangles>(.*?)</triangles>", s, re.S).group(1)
    T = [(int(a), int(b), int(c)) for a, b, c in
         re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', ts)]
    return V, T


def load_stl(path):
    d = open(path, "rb").read()
    n = struct.unpack("<I", d[80:84])[0]
    V, T, idx = [], [], {}
    off = 84
    for _ in range(n):
        f = struct.unpack("<12fH", d[off:off + 50]); off += 50
        tri = []
        for k in range(3):
            p = (f[3 + 3 * k], f[4 + 3 * k], f[5 + 3 * k])
            key = (round(p[0], 5), round(p[1], 5), round(p[2], 5))
            if key not in idx:
                idx[key] = len(V); V.append(p)
            tri.append(idx[key])
        T.append(tuple(tri))
    return V, T


def xform(V, rot_deg=0.0, trans=(0.0, 0.0, 0.0), pre=(0.0, 0.0, 0.0)):
    a = math.radians(rot_deg); ca, sa = math.cos(a), math.sin(a)
    out = []
    for x, y, z in V:
        x += pre[0]; y += pre[1]; z += pre[2]
        out.append((ca * x - sa * y + trans[0], sa * x + ca * y + trans[1], z + trans[2]))
    return out


# ---- parts -----------------------------------------------------------------------------
zf = zipfile.ZipFile(SRC_3MF)
frame_obj = "3D/Objects/planetary-gears-cog-6-small.STEP_1_572.model"
fV, fT = load_3mf_mesh(zf, frame_obj)
# frame mesh is z -6..6; print coords = z+6.  Re-centre the ring on the origin and move the
# whole plate so the ring centre is at PLATE.
fV = xform(fV, trans=(PLATE[0] - RING_CENTRE[0], PLATE[1] - RING_CENTRE[1], 6.0))
sV, sT = load_stl(os.path.join(HERE, "parts/sun.stl"))
pV, pT = load_stl(os.path.join(HERE, "parts/planet.stl"))

sunV = xform(sV, rot_deg=RING_PHASE, trans=(PLATE[0], PLATE[1], 0.0))
ov, oT = load_stl(os.path.join(HERE, "parts/output_carrier.stl"))
outV = xform(ov, trans=(OUT_PLATE[0], OUT_PLATE[1], 0.0))
parts = [("frame", fV, fT), ("sun", sunV, sT)]
for i, ang in enumerate(PLANET_ANGLES):
    th = ang + RING_PHASE
    r = math.radians(th)
    parts.append((f"planet{i+1}",
                  xform(pV, rot_deg=PP + th, trans=(PLATE[0] + C * math.cos(r),
                                                    PLATE[1] + C * math.sin(r), 0.0)), pT))

parts.append(("output", outV, oT))   # separate print, laid beside the spinner on the plate

# ---- write the 3mf (single model file, 6 objects inline) --------------------------------
def model_xml(name, V, T, oid):
    out = [f'  <object id="{oid}" name="{name}" type="model">',
           "   <mesh>", "    <vertices>"]
    out += [f'     <vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in V]
    out += ["    </vertices>", "    <triangles>"]
    out += [f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in T]
    out += ["    </triangles>", "   </mesh>", "  </object>"]
    return "\n".join(out)


xml = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<model unit="millimeter" xml:lang="en-US" '
       'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">',
       ' <metadata name="Title">FAST-Cogs planetary fidget spinner - 5:1 (48T ring / 12T sun / '
       '3 x 18T planets, 24 DP)</metadata>',
       ' <metadata name="Description">Modified from "Planetary Gears Finger Fidget Spinners" '
       'by G-Man Projects (Standard Digital File License): frame mesh unchanged, sun 24T-&gt;12T, '
       'planets 12T-&gt;18T, 6 planets -&gt; 3, ratio 3:1 -&gt; 5:1.</metadata>',
       " <resources>"]
for i, (name, V, T) in enumerate(parts):
    xml.append(model_xml(name, V, T, i + 1))
xml.append(" </resources>")
xml.append(" <build>")
for i in range(len(parts)):
    xml.append(f'  <item objectid="{i+1}"/>')
xml.append(" </build>")
xml.append("</model>")
model = "\n".join(xml)

ct = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
 <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
 <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>
"""
rels = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>
"""
out3mf = os.path.join(HERE, "parts/fastcogs-5to1.3mf")
with zipfile.ZipFile(out3mf, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", ct)
    z.writestr("_rels/.rels", rels)
    z.writestr("3D/3dmodel.model", model)
    z.writestr("Metadata/plate_1.json", '{"name":"fastcogs-5to1"}')

# ---- combined STL ----------------------------------------------------------------------
tris = []
for name, V, T in parts:
    for a, b, c in T:
        tris.append((V[a], V[b], V[c]))
out_stl = os.path.join(HERE, "parts/fastcogs-5to1_pip.stl")
with open(out_stl, "wb") as f:
    f.write(b"fastcogs-5to1 pip".ljust(80, b" "))
    f.write(struct.pack("<I", len(tris)))
    for A, B, C_ in tris:
        u = [B[i] - A[i] for i in range(3)]; v = [C_[i] - A[i] for i in range(3)]
        n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        ln = math.sqrt(sum(k * k for k in n)) or 1.0
        n = [k / ln for k in n]
        f.write(struct.pack("<12fH", *n, *A, *B, *C_, 0))

# ---- mesh-level check: slice the assembly and measure part-to-part gaps ----------------
def slice_segs(V, T, z):
    segs = []
    for a, b, c in T:
        A, B, C_ = V[a], V[b], V[c]
        pts = []
        for P, Q in ((A, B), (B, C_), (C_, A)):
            if (P[2] - z) * (Q[2] - z) < 0:
                t = (z - P[2]) / (Q[2] - P[2])
                pts.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
        if len(pts) == 2:
            segs.append((pts[0], pts[1]))
    return segs


def seg_dist(s1, s2):
    def pt_seg(p, a, b):
        vx, vy = b[0] - a[0], b[1] - a[1]
        L2 = vx * vx + vy * vy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2))
        dx, dy = p[0] - (a[0] + t * vx), p[1] - (a[1] + t * vy)
        return math.hypot(dx, dy)

    def ccw(a, b, c):
        return (c[1] - a[1]) * (b[0] - a[0]) > (b[1] - a[1]) * (c[0] - a[0])

    def inter(a, b, c, d):
        return ccw(a, c, d) != ccw(b, c, d) and ccw(a, b, c) != ccw(a, b, d)

    (a, b), (c, d) = s1, s2
    if inter(a, b, c, d):
        return 0.0
    return min(pt_seg(a, c, d), pt_seg(b, c, d), pt_seg(c, a, b), pt_seg(d, a, b))


def min_gap(Va, Ta, Vb, Tb, z):
    A = slice_segs(Va, Ta, z); B = slice_segs(Vb, Tb, z)
    best = 1e9
    # coarse: only pairs of segments whose bboxes are close
    for s1 in A:
        x1 = (min(s1[0][0], s1[1][0]), max(s1[0][0], s1[1][0]))
        y1 = (min(s1[0][1], s1[1][1]), max(s1[0][1], s1[1][1]))
        for s2 in B:
            if (min(s2[0][0], s2[1][0]) > x1[1] + best or max(s2[0][0], s2[1][0]) < x1[0] - best or
                    min(s2[0][1], s2[1][1]) > y1[1] + best or max(s2[0][1], s2[1][1]) < y1[0] - best):
                continue
            d = seg_dist(s1, s2)
            if d < best:
                best = d
    return best


# ---- mesh sanity: one shell per part, no empty slices (a stray cut can leave a floating
# ---- cap that is still watertight, which check_stl.py's nonmanifold=0 will not catch) ----
def shells(V, T):
    key = lambda p: (round(p[0], 4), round(p[1], 4), round(p[2], 4))
    par = {}

    def find(x):
        par.setdefault(x, x)
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x

    for a, b, c in T:
        ra, rb, rc = find(key(V[a])), find(key(V[b])), find(key(V[c]))
        par[ra] = rb; par[find(rc)] = rb
    return len({find(key(p)) for p in V})


def empty_slices(V, T):
    zs = [p[2] for p in V]
    z = min(zs) + 0.05; bad = []
    while z < max(zs) - 0.05:
        hit = False
        for a, b, c in T:
            A, B, C = V[a], V[b], V[c]
            if (A[2] - z) * (B[2] - z) < 0 or (B[2] - z) * (C[2] - z) < 0 or (C[2] - z) * (A[2] - z) < 0:
                hit = True; break
        if not hit:
            bad.append(round(z, 2))
        z += 0.05
    return bad


for nm, (V, T) in (("frame", (fV, fT)), ("sun", (sunV, sT)), ("planet", (pV, pT)), ("output", (outV, oT))):
    sh = shells(V, T); gaps = empty_slices(V, T)
    print("mesh %-7s shells=%d empty_slices=%s" % (nm, sh, gaps[:5] if gaps else "none"))
    if sh != 1 or gaps:
        sys.exit("mesh check failed for %s (shells=%d, empty z=%s)" % (nm, sh, gaps[:5]))

pd = {name: (V, T) for name, V, T in parts}
print("assembled: frame verts %d, sun %d, planets %d x3" %
      (len(fV), len(sunV), len(pV)))
for z in (0.6, 1.3, 3.5, 4.6, 6.75, 10.7):
    g_sp = min_gap(pd["frame"][0], pd["frame"][1], pd["sun"][0], pd["sun"][1], z)
    g_p = [min_gap(pd["frame"][0], pd["frame"][1], pd[p][0], pd[p][1], z)
           for p in ("planet1", "planet2", "planet3")]
    g_s = [min_gap(pd["sun"][0], pd["sun"][1], pd[p][0], pd[p][1], z)
           for p in ("planet1", "planet2", "planet3")]
    print("z=%4.1f  frame-sun %.3f  frame-planet %.3f/%.3f/%.3f  sun-planet %.3f/%.3f/%.3f"
          % (z, g_sp, *g_p, *g_s))

# ---- play: how far the sun can be pushed off-centre before a tooth touches --------------
def _shift(V, dx):
    return [(x + dx, y, z) for x, y, z in V]


def play_z(Vs, Ts, Vp, Tp, z):
    lo, hi = 0.0, 0.6
    for _ in range(7):
        mid = (lo + hi) / 2
        if min_gap(_shift(Vs, mid), Ts, Vp, Tp, z) > 0.001:
            lo = mid
        else:
            hi = mid
    return lo


for z in (1.3, 4.6):
    p1 = play_z(pd["sun"][0], pd["sun"][1], pd["planet1"][0], pd["planet1"][1], z)
    print("play z=%4.1f  sun slides %.3f mm off-centre (%.3f mm diameter) before the teeth touch"
          % (z, p1, 2 * p1))
