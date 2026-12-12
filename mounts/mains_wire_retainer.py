#!/usr/bin/env python3
"""Mains wire retainer for the transformer's input wires: screws onto one box boss and holds the brown and blue wires
in two snap clips, keeping them against the left wall, away from the low-voltage side.
Needs:  pip install manifold3d numpy      Writes mains_wire_retainer.stl (mm).

Design frame: origin = screw axis at the underside of the pad (the pad sits on top of the boss), +x = towards the wires
(the right-hand side in the rotated box photo), +y = along the wires (they run parallel to y), +z = up.
The STL is written in PRINT orientation: rotated 90 degrees about x so the clip bores are vertical (round layers, no
supports) and the part lies on its 12 mm wide side. The pad outline is an octagon (45 degree facets) and the screw
hole and counterbore are teardrops, so nothing overhangs more than 45 degrees."""
import math, os
import numpy as np
from manifold3d import Manifold, CrossSection

# ---- parameters ---------------------------------------------------------------------------------------------
WIRE_OD = 2.3            # brown / blue wire outside diameter (measured)
BORE = WIRE_OD + 0.3     # clip bore (was +0.2: wires were hard to fit)
SLIT, SLIT_OUT = 2.0, 3.3  # snap opening: narrowest, and at the outer surface (lead-in); both +0.1 on the first version
WALL = 1.5               # clip wall, also the wall between bore and post (1.5 mm suits a UL 94 V-0 filament)
SCREW_D, HEAD_D = 4.3, 8.4   # 4 mm thread-cutting screw: clearance hole, counterbore for the head
PAD_T, CBORE_DEPTH = 4.0, 2.4
PAD_R = 6.0              # pad radius round the screw (boss is 8.5 dia)
POST_X0, POST_X1 = 5.6, 9.6  # post, starts clear of the screw head
WIDTH = 12.0             # size along the wires (y)
CLIP_Z = (6.5, 13.5)     # clip centre heights above the pad underside (one wire in each)
SEG = 48

r_in = BORE / 2
R_out = r_in + WALL
cx = POST_X1 + r_in + WALL                    # clip centre x: full WALL of plastic between the bore and the post face

def circle(c, r, n=SEG): return [(c[0] + r * math.cos(2 * math.pi * k / n), c[1] + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
def cs(pts): return CrossSection([pts])

def clip_2d(zc):
    outer = cs(circle((cx, zc), R_out)) + cs([(POST_X1 - 0.5, zc - R_out), (cx, zc - R_out), (cx, zc + R_out), (POST_X1 - 0.5, zc + R_out)])  # joined to the post by a solid block
    bore = cs(circle((cx, zc), r_in))
    slit = cs([(cx, zc - SLIT / 2), (cx + r_in + 0.3, zc - SLIT / 2), (cx + R_out + 0.01, zc - SLIT_OUT / 2),
               (cx + R_out + 0.01, zc + SLIT_OUT / 2), (cx + r_in + 0.3, zc + SLIT / 2), (cx, zc + SLIT / 2)])
    return outer, bore, slit

def teardrop(r, cut=None):
    """Circle of radius r with a 45 degree roof towards +y (prints without support when +y is up); optional flat cut."""
    h = r * math.sqrt(2) if cut is None else cut
    w = r * math.sqrt(2) - h
    tri = [(-r / math.sqrt(2), r / math.sqrt(2)), (-w, h), (w, h), (r / math.sqrt(2), r / math.sqrt(2))] if cut else \
          [(-r / math.sqrt(2), r / math.sqrt(2)), (0, h), (r / math.sqrt(2), r / math.sqrt(2))]
    return cs(circle((0, 0), r)) + cs(tri)

top = CLIP_Z[-1] + R_out
profile = cs([(POST_X0, 0), (POST_X1, 0), (POST_X1, top), (POST_X0, top)])
for zc in CLIP_Z:
    profile = profile + clip_2d(zc)[0]
for zc in CLIP_Z:
    profile = profile - clip_2d(zc)[1] - clip_2d(zc)[2]

# profile is in (x, z): extrude along its own z, then rotate so that it extrudes along y and 2D-y becomes z
post = Manifold.extrude(profile, WIDTH).translate((0, 0, -WIDTH / 2)).rotate((90, 0, 0))

R_OCT = PAD_R / math.cos(math.pi / 8)         # octagon with flats on the sides: 12 mm across, 45 degree facets
octagon = [(R_OCT * math.cos(math.pi / 8 + k * math.pi / 4), R_OCT * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
pad2d = cs(octagon) + cs([(0, -PAD_R), (POST_X1, -PAD_R), (POST_X1, PAD_R), (0, PAD_R)])
pad = Manifold.extrude(pad2d, PAD_T)
pad = pad - Manifold.extrude(teardrop(SCREW_D / 2), PAD_T + 2).translate((0, 0, -1))
pad = pad - Manifold.extrude(teardrop(HEAD_D / 2, cut=4.6), CBORE_DEPTH + 1).translate((0, 0, PAD_T - CBORE_DEPTH))

part = (pad + post).rotate((90, 0, 0))        # print orientation: design y becomes up, design z becomes -y
part = part.translate((0, 0, -part.bounding_box()[2]))   # lowest point on the bed
mesh = part.to_mesh()
v, t = np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mains_wire_retainer.stl")
with open(out, "w") as f:
    f.write("solid mains_wire_retainer\n")
    for a, b, c in t:
        f.write("facet normal 0 0 0\n outer loop\n")
        for i in (a, b, c): f.write("  vertex %.5f %.5f %.5f\n" % tuple(v[i]))
        f.write(" endloop\nendfacet\n")
    f.write("endsolid mains_wire_retainer\n")
lo, hi = v.min(0), v.max(0)
print("manifold:", part.status().name, "| volume %.1f mm3" % part.volume(), "| bbox x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f" % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
print("clip centre %.2f mm from the screw axis; wire centres %s mm above the pad underside; clip OD %.2f, bore %.2f, slit %.1f" % (cx, CLIP_Z, 2 * R_out, BORE, SLIT))
