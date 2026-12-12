#!/usr/bin/env python3
"""3D-printable drilling guide for the fused C14 inlet cut-out (Multicomp Pro JR-101-1F). Plain Python, no libraries.
Writes c14_drill_guide.stl (mm). Print flat, no supports.

Corner holes: drill DRILL_CORNER mm at the four corners of the 27 x 31 cut-out, with each hole's EDGE on the cut lines
(centre inset = drill radius), so the corners come out with a radius of DRILL_CORNER/2 (the datasheet drawing shows ~2 mm).
Then saw / nibble / file between the holes. Two more holes guide the 3.5 mm M3 mounting holes, 36.0 apart."""
import math, os
from collections import Counter

CUT_W, CUT_H = 27.0, 31.0          # cut-out (27.0 +0.3/-0 wide)
DRILL_CORNER = 4.0                 # corner drill diameter
DRILL_MOUNT, PITCH = 3.5, 36.0     # M3 clearance holes, centre to centre
CLEAR = 0.2                        # extra diameter in the printed guide holes so the drill turns freely
PLATE_W, PLATE_H, PLATE_T = 50.0, 41.0, 4.0
NOTCH_W, NOTCH_D = 2.0, 1.2        # V notches at the edge midpoints: line up with pencil centre lines on the box
SEG = 48

def circle(cx, cy, r, ccw=True):
    # half-step phase offset: no vertex sits exactly on a horizontal line through another hole's vertex (keeps bridging generic)
    ph = math.pi / SEG
    pts = [(cx + r * math.cos(2 * math.pi * k / SEG + ph), cy + r * math.sin(2 * math.pi * k / SEG + ph)) for k in range(SEG)]
    return pts if ccw else pts[::-1]

def area2(p):  # twice the signed area
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))

hw, hh = PLATE_W / 2, PLATE_H / 2
outer = [(-hw, -hh), (-NOTCH_W / 2, -hh), (0, -hh + NOTCH_D), (NOTCH_W / 2, -hh),
         (hw, -hh), (hw, -NOTCH_W / 2), (hw - NOTCH_D, 0), (hw, NOTCH_W / 2),
         (hw, hh), (NOTCH_W / 2, hh), (0, hh - NOTCH_D), (-NOTCH_W / 2, hh),
         (-hw, hh), (-hw, NOTCH_W / 2), (-hw + NOTCH_D, 0), (-hw, -NOTCH_W / 2)]
rc = DRILL_CORNER / 2
holes = [circle(sx * (CUT_W / 2 - rc), sy * (CUT_H / 2 - rc), (DRILL_CORNER + CLEAR) / 2, False)
         for sx in (-1, 1) for sy in (-1, 1)]
holes += [circle(sx * PITCH / 2, 0, (DRILL_MOUNT + CLEAR) / 2, False) for sx in (-1, 1)]

def bridge(poly, hole):
    """Merge a hole into the polygon by a bridge from the hole's rightmost vertex to a visible polygon vertex."""
    m = max(range(len(hole)), key=lambda i: hole[i][0]); M = hole[m]
    best = None
    for i in range(len(poly)):   # nearest polygon edge crossed by the ray from M towards +x
        a, b = poly[i], poly[(i + 1) % len(poly)]
        if (a[1] - M[1]) * (b[1] - M[1]) <= 0 and a[1] != b[1]:
            x = a[0] + (M[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            if x >= M[0] - 1e-9 and (best is None or x < best[0]):
                best = (x, i)
    x, i = best
    a, b = poly[i], poly[(i + 1) % len(poly)]
    pi = i if a[0] > b[0] else (i + 1) % len(poly)
    P, I = poly[pi], (x, M[1])
    def inside(q):
        d = lambda p1, p2, p3: (p1[0]-p3[0])*(p2[1]-p3[1]) - (p2[0]-p3[0])*(p1[1]-p3[1])
        d1, d2, d3 = d(q, M, P), d(q, P, I), d(q, I, M)
        return not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0))
    for j, q in enumerate(poly):  # a reflex vertex inside triangle M-I-P blocks the view: use the one at the least angle
        if q != P and inside(q) and q[0] > M[0]:
            if math.atan2(abs(q[1] - M[1]), q[0] - M[0]) < math.atan2(abs(P[1] - M[1]), P[0] - M[0]):
                P, pi = q, j
    return poly[:pi + 1] + hole[m:] + hole[:m + 1] + poly[pi:]

def earclip(poly):
    idx, tris = list(range(len(poly))), []
    def cross(a, b, c): return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
    def inside(p, a, b, c):   # on an edge counts as inside (it would make a T-junction); shared bridge vertices do not
        if p in (a, b, c):
            return False
        return cross(a, b, p) >= -1e-9 and cross(b, c, p) >= -1e-9 and cross(c, a, p) >= -1e-9
    while len(idx) > 3:
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = poly[i0], poly[i1], poly[i2]
            if cross(a, b, c) <= 1e-12:
                continue
            if any(inside(poly[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append((a, b, c)); del idx[k]; break
        else:
            for k in range(len(idx)):   # no ear: drop a degenerate (collinear / duplicate) vertex
                i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
                if abs(cross(poly[i0], poly[i1], poly[i2])) <= 1e-9:
                    del idx[k]; break
            else:
                raise RuntimeError("triangulation stuck")
    tris.append(tuple(poly[i] for i in idx))   # the last remaining triangle
    return tris

assert area2(outer) > 0
poly = outer
for h in sorted(holes, key=lambda h: -max(p[0] for p in h)):
    poly = bridge(poly, h)
flat = earclip(poly)

r5 = lambda v: tuple(round(x, 5) for x in v)
tris = []
for a, b, c in flat:
    tris.append((r5((*a, PLATE_T)), r5((*b, PLATE_T)), r5((*c, PLATE_T))))   # top
    tris.append((r5((*a, 0)), r5((*c, 0)), r5((*b, 0))))                      # bottom
for loop in [outer] + holes:                                                   # side walls (holes run clockwise)
    for i in range(len(loop)):
        a, b = loop[i], loop[(i + 1) % len(loop)]
        A0, B0, A1, B1 = r5((*a, 0)), r5((*b, 0)), r5((*a, PLATE_T)), r5((*b, PLATE_T))
        tris += [(A0, B0, B1), (A0, B1, A1)]

edges = Counter((t[i], t[(i + 1) % 3]) for t in tris for i in range(3))
watertight = all(n == 1 and edges[(b, a)] == 1 for (a, b), n in edges.items())
volume = sum(a[0]*(b[1]*c[2]-b[2]*c[1]) - a[1]*(b[0]*c[2]-b[2]*c[0]) + a[2]*(b[0]*c[1]-b[1]*c[0]) for a, b, c in tris) / 6
expect = (area2(outer) + sum(area2(h) for h in holes)) / 2 * PLATE_T          # holes have negative area
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "c14_drill_guide.stl")
with open(out, "w") as f:
    f.write("solid c14_drill_guide\n")
    for t in tris:
        f.write("facet normal 0 0 0\n outer loop\n")
        f.writelines("  vertex %.5f %.5f %.5f\n" % v for v in t)
        f.write(" endloop\nendfacet\n")
    f.write("endsolid c14_drill_guide\n")
print("triangles:", len(tris), "| watertight:", watertight, "| volume %.1f vs expected %.1f mm3" % (volume, expect))
