#!/usr/bin/env python3
"""Full-size (1:1) A4 drilling/cut-out template for the fused C14 inlet, Multicomp Pro JR-101-1F.
Dimensions from the datasheet's panel cut-out drawing (V1.0, 05/02/21). Writes c14_cutout_template.pdf."""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

CUT_W, CUT_H = 27.0, 31.0     # cut-out (datasheet: 27.0 +0.3/-0 wide, 31.0 high)
CORNER_R = 2.0                # corner radius: read off the drawing, not dimensioned in the datasheet
HOLE_PITCH, HOLE_D = 36.0, 3.5  # two M3 holes on the horizontal centre line
FLANGE_W, FLANGE_H = 44.0, 33.0  # flange footprint, for clearance only

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "c14_cutout_template.pdf")
W, H = A4
c = canvas.Canvas(out, pagesize=A4)
c.setTitle("Fused C14 inlet cut-out template (1:1)")
cx, cy = W / 2, H / 2 + 20 * mm   # template centre on the page

def line(x1, y1, x2, y2, w=0.25, dash=None):
    c.setLineWidth(w); c.setDash(*(dash or ([], 0)))
    c.line(x1, y1, x2, y2); c.setDash([], 0)

def label(x, y, text, size=8, font="Helvetica", align="c", bg=True):
    c.setFont(font, size)
    w = c.stringWidth(text, font, size)
    x0 = x - w / 2 if align == "c" else (x if align == "l" else x - w)
    if bg:
        c.setFillGray(1); c.rect(x0 - 0.8 * mm, y - 0.9 * mm, w + 1.6 * mm, size * 0.352778 * mm + 1.2 * mm, stroke=0, fill=1)
    c.setFillGray(0); c.drawString(x0, y, text)

# Title and instructions
c.setFont("Helvetica-Bold", 14)
c.drawString(15 * mm, H - 18 * mm, "Fused C14 inlet - panel cut-out template (Multicomp Pro JR-101-1F)")
c.setFont("Helvetica", 9)
c.drawString(15 * mm, H - 24 * mm, "PRINT AT 100% / ACTUAL SIZE (not 'fit to page'). Check the 100 mm scale bar at the bottom with a rule before using.")
c.drawString(15 * mm, H - 29 * mm, "Tape or glue to the box, centre-punch the two hole centres, drill 3.5 mm, then cut out the rectangle.")

# Centre lines extended past the cut-out, with ticks every 10 mm, to align with marks on the box
line(cx - 55 * mm, cy, cx + 55 * mm, cy, 0.3, ([4, 2], 0))
line(cx, cy - 45 * mm, cx, cy + 45 * mm, 0.3, ([4, 2], 0))
for k in range(-50, 51, 10):
    line(cx + k * mm, cy - 1.5 * mm, cx + k * mm, cy + 1.5 * mm, 0.3)
for k in range(-40, 41, 10):
    line(cx - 1.5 * mm, cy + k * mm, cx + 1.5 * mm, cy + k * mm, 0.3)

# Flange footprint (clearance only)
c.setStrokeGray(0.5)
c.setLineWidth(0.3); c.setDash(1, 2)
c.rect(cx - FLANGE_W / 2 * mm, cy - FLANGE_H / 2 * mm, FLANGE_W * mm, FLANGE_H * mm)
c.setDash([], 0); c.setStrokeGray(0)
label(cx, cy - FLANGE_H / 2 * mm - 4 * mm, "dotted: flange footprint 44 x 33 (clearance only, do not cut)", 7)

# Cut-out outline (heavy)
c.setLineWidth(0.8)
c.roundRect(cx - CUT_W / 2 * mm, cy - CUT_H / 2 * mm, CUT_W * mm, CUT_H * mm, CORNER_R * mm)

# Mounting holes with crosshairs
for sx in (-1, 1):
    hx = cx + sx * HOLE_PITCH / 2 * mm
    c.setLineWidth(0.5); c.circle(hx, cy, HOLE_D / 2 * mm)
    line(hx - 4 * mm, cy, hx + 4 * mm, cy, 0.5)
    line(hx, cy - 4 * mm, hx, cy + 4 * mm, 0.5)

# Labels and dimensions
label(cx, cy - 1.5 * mm, "CUT", 10, "Helvetica-Bold")
label(cx, cy - 7 * mm, "27.0 x 31.0 mm")
label(cx, cy - 11.5 * mm, "(27.0 wide: +0.3 / -0)", 7)
label(cx - HOLE_PITCH / 2 * mm - 5 * mm, cy + 1.5 * mm, "DRILL 3.5 mm", 8, align="r")
label(cx + HOLE_PITCH / 2 * mm + 5 * mm, cy + 1.5 * mm, "DRILL 3.5 mm", 8, align="l")
dy = cy + CUT_H / 2 * mm + 9 * mm   # 36 mm hole-pitch dimension line above
line(cx - 18 * mm, dy, cx + 18 * mm, dy, 0.3)
line(cx - 18 * mm, dy - 2 * mm, cx - 18 * mm, dy + 2 * mm, 0.3); line(cx + 18 * mm, dy - 2 * mm, cx + 18 * mm, dy + 2 * mm, 0.3)
line(cx - 18 * mm, cy + 4 * mm, cx - 18 * mm, dy, 0.15); line(cx + 18 * mm, cy + 4 * mm, cx + 18 * mm, dy, 0.15)
label(cx, dy + 2 * mm, "36.0 between hole centres (both holes on the centre line)")
for i, t in enumerate(["Orientation: the cut-out is symmetric, so the inlet can go",
                       "either way up. The fuse door is at one of the 27 mm-wide",
                       "(top/bottom) edges: decide which before drilling."]):
    label(cx + 30 * mm, cy + 38 * mm - i * 3.8 * mm, t, 8, align="l", bg=False)

# Notes
c.setFont("Helvetica", 8)
notes = [
    "Source: Multicomp Pro JR-101-1F datasheet V1.0: cut-out 27.0 +0.3/-0 x 31.0, two dia 3.5 holes 36.0 apart. The ~2 mm corner radius is read off the drawing (not dimensioned).",
    "Cut on the line (or just inside) and file to fit: the datasheet allows 27.0 to 27.3 mm wide.",
    "The inlet is ~27 mm deep to the terminal tips: leave room behind the panel for the terminals, wiring and fuse door.",
    "Mains parts go in the mains box, separate from the ELV control box (see the site notes).",
]
y = 50 * mm
for t in notes:
    for ln in simpleSplit(t, "Helvetica", 8, W - 30 * mm):
        c.drawString(15 * mm, y, ln); y -= 3.8 * mm
    y -= 1 * mm

# 100 mm scale bar with 10 mm ticks
bx, by = 55 * mm, 25 * mm
line(bx, by, bx + 100 * mm, by, 0.5)
for k in range(0, 101, 10):
    line(bx + k * mm, by, bx + k * mm, by + (3 if k % 50 == 0 else 2) * mm, 0.5)
c.drawCentredString(bx + 50 * mm, by - 5 * mm, "Scale check: this bar must measure exactly 100 mm")
c.showPage(); c.save()
print("wrote", out)
