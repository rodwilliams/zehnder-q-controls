#!/usr/bin/env python3
"""Parametric 3D-printable DIN-rail carrier plate with integral LEGO-style pegs, for the M5Stack Unit DAC2,
Unit Mini CAN and an AtomS3R + Atomic ToUnit Base stack.

Generates STL files (needs: pip install numpy trimesh manifold3d shapely mapbox_earcut scipy networkx rtree matplotlib):
    python3 mounts/din_carrier.py
      -> din_carrier.stl     the carrier plate (slides onto the rail from its end)
         preview_*.png

Coordinates (mm): x along the rail, y across it (+y = top), z out of the plate (+z = front, where the modules go,
-z = towards the wall). The plate's back face (z = 0) rests on the front of the rail's flanges; hooks hold it.

LAYOUT: the ToUnit base plugs straight into the DAC2's Grove socket, so the DAC2 and the S3R stack sit END TO END,
one above the other across the rail (DAC2 below with its terminal block at the bottom, S3R stack above); the
Mini CAN sits beside the DAC2 in a second column. Each M5 unit has TWO through-holes 16 mm apart across its width.

MEASURED (M5Stack's STL structure files, repo m5stack/M5_Hardware): Unit DAC2 and Unit Mini CAN (identical case):
  24 x 32 x 10.2 mm; holes 16.0 mm apart (+-8.0 about the centre line), dia ~4.8-5.0 (LEGO Technic: 4.8), on a line
  4.0 mm from the middle of the length towards the Grove end = 12.0 mm from the Grove end.
MEASURED BY THE USER (calipers, DAC2 plugged into the ToUnit base): between the base's holes and the unit's holes,
inner edge to inner edge 11.3 mm, outer edge to outer edge 20.6 mm -> hole lines 15.95 mm apart and an AVERAGE hole
diameter of 4.65 mm. The 15.95 mm print twisted the unit slightly on the connector, so BASE_HOLE_FROM_PLUG = 4.0 mm (hole lines 16.0 mm apart). The unit holes are ~4.8-5.0 in M5Stack's CAD,
so the base's holes may be smaller (~4.3-4.5): the base pegs have their own diameter, PEG_D_BASE. CONFIRMED by the
user: the base's two holes are the same distance apart as the unit's (16 mm) and in line with them.

PRINT: back face DOWN on the bed (pegs point up). The solid core and skirt mean there is nothing to support except
5.9 mm bridges. Use PETG, ABS/ASA or nylon (not PLA: it creeps and is brittle). 3-4 perimeters, 40 %+ infill.
INSTALL: the hooks are rigid on both edges, so slide the plate onto the rail from one end (take an end stop off).
"""
import numpy as np, trimesh, os
from shapely.geometry import Polygon
from trimesh import creation as cr

# ----------------------------------------------------------------------------- rail (TS35 x 7.5)
EDGE = 17.5            # flange outer edge: half of the 35 mm width
FLANGE_T = 1.0         # rail steel thickness (1.5 for heavy rails)
FLANGE_W = 4.0         # flange width (outer edge to the channel wall)
RAIL_H = 7.5
CHANNEL_HALF = 12.5    # channel inner half-width (walls at 12.5..13.5)
CLR = 0.4              # clearance round the rail
# ----------------------------------------------------------------------------- plate / hooks
T = 6.0                # plate thickness (z 0..T): thick enough for the 45-degree roof of the rail pockets
KEEL = 3.5             # solid core and skirt below the plate (z -KEEL..0): the part stands on these on the bed
KEEL_HALF = 12.0       # keel half width: fits inside the channel (12.5)
ARM = EDGE + CLR       # inner face of the hook arm (17.9)
FOOT_T = 2.0
FOOT_OVERLAP = 2.8     # foot under the flange
Z_FOOT_TOP = -(FLANGE_T + 0.5)   # pocket floor: 0.5 mm of play under the 1.0 mm flange (a flat roof drooped and closed the old 0.3)
Z_FOOT_BOT = -KEEL
LAND = 1.5                      # flat part of the pocket roof next to the arm (a 1.5 mm cantilever); beyond it the roof slopes 45 degrees
HOOK_W = 10.0
MARGIN = 4.0
# ----------------------------------------------------------------------------- modules
UNIT_W, UNIT_L = 24.0, 32.0
HOLE_PITCH = 16.0
HOLE_FROM_GROVE = 12.0      # M5 unit: hole line is this far from the Grove end
BASE_LEN = 30.2             # Atomic ToUnit Base length (its plug end meets the DAC2's Grove end)
BASE_HOLE_FROM_PLUG = 4.0   # hole lines 16.0 mm apart: the user's print with 15.95 twisted the unit on the connector
PEG_D = 4.9                 # peg diameter for the M5 units: user's peg test, 4.9 mm is the right fit
PEG_D_BASE = 4.9            # peg diameter for the ToUnit base: user's peg test, 4.9 mm is the right fit
PEG_H = 8.0
GAP = 8.0                   # between columns (keeps the 8 mm LEGO grid)
YD = -12.0                  # y of the DAC2/Mini CAN hole line (their Grove end is at y = 0)
Y_MIN, Y_MAX = -35.0, 34.0  # plate extent across the rail

def box(x0, x1, y0, y1, z0, z1):
    m = cr.box(extents=(x1 - x0, y1 - y0, z1 - z0))
    m.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return m

def prism_yz(pts, x0, x1):
    m = cr.extrude_polygon(Polygon(pts), height=x1 - x0)
    m.apply_transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float))
    return m

def peg(x, y, z0, d=PEG_D, h=PEG_H):
    r = d / 2; c = 0.5
    prof = [(0, 0), (r, 0), (r, h - c), (r - c, h), (0, h)]
    m = cr.revolve(np.array(prof), sections=48)       # axis = z
    m.apply_translation((x, y, z0))
    return m

def union(parts):
    return trimesh.boolean.union(parts, engine="manifold")

def pocket(side):
    """Empty space for a rail flange, in (y, z), extruded along x. Roof: flat for LAND next to the arm, then a 45 degree
    slope rising towards the middle, so every layer overhangs the one below by at most one layer height (self-supporting).
    Open at the bottom between the keel and the foot, so the rail can slide in from the end."""
    yk = KEEL_HALF
    yc = ARM - LAND
    ztop = yc - yk                         # roof height where it meets the keel face
    pts = [(yk, -KEEL - 1), (ARM, -KEEL - 1), (ARM, 0), (yc, 0), (yk, ztop)]
    assert ztop < T - 1.0, "plate too thin for the roof"
    return [(side * y, z) for (y, z) in pts]

def foot(x0, x1, side):
    yt = side * (EDGE - FOOT_OVERLAP); ya = side * (ARM + 0.05)
    lo, hi = sorted((yt, ya))
    return box(x0, x1, lo, hi, Z_FOOT_BOT, Z_FOOT_TOP)

def carrier(L, y_min, y_max, columns):
    block = box(0, L, y_min, y_max, -KEEL, T)
    for side in (+1, -1):
        block = trimesh.boolean.difference([block, prism_yz(pocket(side), -1, L + 1)], engine="manifold")
    parts = [block]
    for x0 in (MARGIN, L - MARGIN - HOOK_W):
        for side in (+1, -1):
            parts.append(foot(x0, x0 + HOOK_W, side))
    for (cx, ys, d) in columns:
        for y in ys:
            for dx in (-HOLE_PITCH / 2, HOLE_PITCH / 2):
                parts.append(peg(cx + dx, y, T, d=d))
    return union(parts)

def overhangs(m, name):
    """Area of faces that face downwards more steeply than 45 degrees from horizontal and are not on the bed."""
    n = m.face_normals; c = m.triangles_center
    bad = (n[:, 2] < -0.72) & (c[:, 2] > -KEEL + 0.05)
    print(f"  {name}: unsupported overhang area {m.area_faces[bad].sum():.1f} mm2 ({bad.sum()} faces)" + (f", at z={np.round(np.unique(np.round(c[bad,2],1)),1)}" if bad.any() else ""))

def report(name, m):
    print(f"{name}: watertight={m.is_watertight} volume={m.volume:.0f} mm3 size={np.round(m.bounds[1]-m.bounds[0],1)} mm")

out = os.path.dirname(os.path.abspath(__file__))
cA = MARGIN + UNIT_W / 2                 # stack column (DAC2 + S3R)
cB = cA + UNIT_W + GAP                   # Mini CAN column
L = cB + UNIT_W / 2 + MARGIN
yb = YD + HOLE_FROM_GROVE + BASE_HOLE_FROM_PLUG    # the base's hole line
columns = [(cA, [YD], PEG_D), (cA, [yb], PEG_D_BASE), (cB, [YD], PEG_D)]
m = carrier(L, Y_MIN, Y_MAX, columns); m.export(os.path.join(out, "din_carrier.stl")); report("din_carrier.stl", m); overhangs(m, "carrier")

# ----------------------------------------------------------------------------- previews
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
fig, ax = plt.subplots(figsize=(7.5, 9))
ax.add_patch(Rectangle((0, Y_MIN), L, Y_MAX - Y_MIN, fc="#dfe3ea", ec="#333"))
ax.add_patch(Rectangle((-2, -EDGE), L + 4, 2 * EDGE, fc="none", ec="#888", ls="--"))
ax.text(L / 2, -EDGE + 1.2, "DIN rail (35 mm)", ha="center", fontsize=8, color="#777")
def unit(cx, y_grove, label, color):
    ax.add_patch(Rectangle((cx - UNIT_W / 2, y_grove - UNIT_L), UNIT_W, UNIT_L, fc="none", ec=color, lw=1.5))
    ax.text(cx, y_grove - UNIT_L + 2.2, label, ha="center", fontsize=8, color=color)
unit(cA, 0.0, "DAC2 (terminals down)", "#1f6feb"); unit(cB, 0.0, "Mini CAN", "#1f6feb")
ax.add_patch(Rectangle((cA - UNIT_W / 2, 0), UNIT_W, BASE_LEN, fc="none", ec="#cc6600", lw=1.5, ls="--"))
ax.text(cA, BASE_LEN - 3, "ToUnit base\n+ AtomS3R\n(hole line measured)", ha="center", va="center", fontsize=8, color="#cc6600")
for (cx, ys, d) in columns:
    for y in ys:
        for dx in (-HOLE_PITCH / 2, HOLE_PITCH / 2):
            ax.add_patch(Circle((cx + dx, y), d / 2, fc="#1f6feb", ec="#0b3d91"))
for x0 in (MARGIN, L - MARGIN - HOOK_W):
    for s, col in ((+1, "#e5534b"), (-1, "#e5534b")):
        ax.add_patch(Rectangle((x0, s * (EDGE - FOOT_OVERLAP) if s > 0 else -EDGE - 0.4), HOOK_W, 3.2, fc=col, alpha=.45, ec="none"))
ax.set_xlim(-3, L + 3); ax.set_ylim(Y_MIN - 3, Y_MAX + 3); ax.set_aspect("equal")
ax.set_xlabel("x along the rail (mm)"); ax.set_ylabel("y across the rail (mm)")
ax.set_title("Carrier, front (module) side: blue = pegs, red = hook feet behind the plate")
plt.tight_layout(); plt.savefig(os.path.join(out, "preview_front.png"), dpi=80); plt.close()

def section(mesh, x, fn, title):
    sec = mesh.section(plane_origin=(x, 0, 0), plane_normal=(1, 0, 0))
    p2, _ = sec.to_planar(to_2D=np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1]], float))
    fig, ax = plt.subplots(figsize=(11, 4.6))
    for (y0, y1, z0, z1) in [(-EDGE, -EDGE + FLANGE_W, -FLANGE_T, 0), (EDGE - FLANGE_W, EDGE, -FLANGE_T, 0),
                             (-CHANNEL_HALF - 1, -CHANNEL_HALF, -RAIL_H, 0), (CHANNEL_HALF, CHANNEL_HALF + 1, -RAIL_H, 0),
                             (-CHANNEL_HALF - 1, CHANNEL_HALF + 1, -RAIL_H, -RAIL_H + 1)]:
        ax.add_patch(Rectangle((y0, z0), y1 - y0, z1 - z0, fc="#9aa3ad", ec="#444"))
    for poly in p2.polygons_full:
        xy = np.array(poly.exterior.coords); ax.fill(xy[:, 0], xy[:, 1], fc="#5ea1ff", ec="#0b3d91", alpha=.85)
    ax.axhline(-KEEL, color="#c33", lw=1, ls=":"); ax.text(-EDGE - 1, -KEEL - 0.9, "print bed", color="#c33", fontsize=8)
    ax.set_aspect("equal"); ax.set_xlabel("y across the rail (mm)"); ax.set_ylabel("z (mm); + is the module side"); ax.grid(alpha=.3)
    ax.set_title(title); plt.tight_layout(); plt.savefig(os.path.join(out, fn), dpi=80); plt.close()

section(m, MARGIN + HOOK_W / 2, "preview_section.png", "Through a hook foot: 45-degree roof, 0.5 mm play under the flange (blue = printed, grey = TS35 rail)")
section(m, L / 2, "preview_section_between.png", "Between the hooks: open pocket, roof self-supporting")
print("previews written")
