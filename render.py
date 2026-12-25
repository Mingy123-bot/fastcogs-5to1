#!/usr/bin/env python3
"""Quick renders of the assembled 3mf/STL: a z-slice plan view (the gear mesh at the tooth
bands) and an orthographic iso view.  No deps beyond PIL."""
import struct, math, os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))


def load_stl(path):
    d = open(path, "rb").read()
    n = struct.unpack("<I", d[80:84])[0]
    tris = []
    off = 84
    for _ in range(n):
        f = struct.unpack("<12fH", d[off:off + 50]); off += 50
        tris.append(((f[3], f[4], f[5]), (f[6], f[7], f[8]), (f[9], f[10], f[11])))
    return tris


def load_parts():
    """parts as (colour, triangles) read back from the assembled 3mf"""
    import zipfile, re
    z = zipfile.ZipFile(os.path.join(HERE, "parts/fastcogs-5to1.3mf"))
    s = z.read("3D/3dmodel.model").decode()
    cols = {"frame": (70, 80, 95), "sun": (205, 205, 215),
            "planet1": (225, 160, 50), "planet2": (225, 160, 50), "planet3": (225, 160, 50),
            "output": (215, 105, 45)}
    parts = []
    for m in re.finditer(r'<object id="\d+" name="(\w+)" type="model">(.*?)</object>', s, re.S):
        name, body = m.group(1), m.group(2)
        vs = [(float(a), float(b), float(c)) for a, b, c in
              re.findall(r'<vertex x="([-\d.eE]+)" y="([-\d.eE]+)" z="([-\d.eE]+)"', body)]
        ts = [(int(a), int(b), int(c)) for a, b, c in
              re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', body)]
        parts.append((name, cols.get(name, (200, 100, 100)), [(vs[a], vs[b], vs[c]) for a, b, c in ts]))
    return parts


def slice_plot(parts, z, out, scale=9.0):
    W = H = int(72 * scale)
    im = Image.new("RGB", (W, H), (250, 250, 250))
    dr = ImageDraw.Draw(im)
    for _n, col, tris in parts:
        segs = []
        for A, B, C in tris:
            pts = []
            for P, Q in ((A, B), (B, C), (C, A)):
                if (P[2] - z) * (Q[2] - z) < 0:
                    t = (z - P[2]) / (Q[2] - P[2])
                    pts.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
            if len(pts) == 2:
                segs.append(pts)
        x0, y0 = 90.0, 89.5
        for (x1, y1), (x2, y2) in segs:
            dr.line([(W / 2 + (x1 - x0) * scale, H / 2 - (y1 - y0) * scale),
                     (W / 2 + (x2 - x0) * scale, H / 2 - (y2 - y0) * scale)], fill=col, width=2)
    im.save(out)


def iso_plot(parts, out, scale=11.0, az=35.0, el=32.0, shift=None, centre=(90.0, 90.0)):
    a, e = math.radians(az), math.radians(el)
    ca, sa, ce, se = math.cos(a), math.sin(a), math.cos(e), math.sin(e)

    def proj(p):
        x, y, z = p[0] - centre[0], p[1] - centre[1], p[2]
        return (x * ca - y * sa, (x * sa + y * ca) * se + z * ce, (x * sa + y * ca) * ce - z * se)

    items = []
    for name, col, tris in parts:
        if name == "output":
            # the 3mf stores the output knob in its PRINT pose (flipped, pins up, beside the
            # spinner); for the assembled view flip it back and drop it on the spinner
            if not shift:
                pass
            else:
                tris = [((a[0] - 70.0, a[1], 18.0 - a[2]), (b[0] - 70.0, b[1], 18.0 - b[2]),
                         (c[0] - 70.0, c[1], 18.0 - c[2])) for a, b, c in tris]
        for A, B, C in tris:
            u = [B[i] - A[i] for i in range(3)]; v = [C[i] - A[i] for i in range(3)]
            n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
            ln = math.sqrt(sum(k * k for k in n)) or 1.0
            n = [k / ln for k in n]
            shade = max(0.25, abs(n[0] * 0.45 + n[1] * 0.45 + n[2] * 0.77))
            p = [proj(A), proj(B), proj(C)]
            items.append((sum(q[2] for q in p) / 3.0, [tuple(col[k] * shade for k in range(3)) for _ in range(1)][0],
                          [(q[0], q[1]) for q in p]))
    items.sort(key=lambda t: -t[0])
    W = H = int(120 * scale)
    im = Image.new("RGB", (W, H), (250, 250, 250))
    dr = ImageDraw.Draw(im)
    for _, col, poly in items:
        pts = [(W / 2 + x * scale, H / 2 - (y - 6) * scale) for x, y in poly]
        dr.polygon(pts, fill=tuple(int(c) for c in col))
    im.save(out)


if __name__ == "__main__":
    parts = load_parts()
    slice_plot(parts, 1.5, os.path.join(HERE, "parts/slice_z1.5.png"))
    slice_plot(parts, 5.9, os.path.join(HERE, "parts/slice_z6.png"))   # 5.9: just off the bulge apex plane (z=6 is a vertex plane)
    iso_plot(parts, os.path.join(HERE, "preview_plate.png"), scale=9.0,
             shift={}, centre=(124.0, 90.0))
    iso_plot(parts, os.path.join(HERE, "preview.png"), scale=12.0, shift=True)
    print("wrote parts/slice_z1.5.png, parts/slice_z6.png, preview.png, preview_plate.png")
