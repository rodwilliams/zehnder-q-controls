#!/usr/bin/env python3
"""Printable labels for the control box (A4, printed at 100 %, cut along the dashed lines).
Needs:  pip install reportlab      Writes lid_labels.pdf next to this script.

  A  terminal schedule (inside of the lid)                              top of the page
  D  CAN cable colours (next to the Mini CAN Unit)                      second row, left
  E  software (UC1 firmware, service WiFi, QR code to the project docs) second row, right
  B  mains warning and fuse label (next to the inlet / on the lid)      bottom of the page, left
  C  cable gland tags (CAN to the Q, damper cables)                     bottom of the page, right

Terminal numbers, wire colours and gland positions are the owner's description of the box (see
docs/din-rail-mount.md); change the tables below if the wiring changes.
Tip: print on self-adhesive label paper, or print on paper and laminate before cutting."""
import os
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF

DOCS_URL = "https://github.com/rodwilliams/zehnder-q-controls"   # same as docs_url in documentation_local.yml

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lid_labels.pdf")
PAGE_W, PAGE_H = 210 * mm, 297 * mm

CORE = {  # core name -> (base colour, stripe colour or None)
    "orange": (colors.HexColor("#f28c1e"), None),
    "orange/white": (colors.white, colors.HexColor("#f28c1e")),
    "green": (colors.HexColor("#2e9e44"), None),
    "blue/white": (colors.white, colors.HexColor("#2f6fd0")),
    "brown/white": (colors.white, colors.HexColor("#8b5a2b")),
    "red": (colors.HexColor("#d62828"), None),
    "black": (colors.black, None),
    "white": (colors.white, None),
    "yellow": (colors.HexColor("#f2d21e"), None),
    "green/yellow": (colors.HexColor("#2e9e44"), colors.HexColor("#f2d21e")),
}

c = canvas.Canvas(OUT, pagesize=(PAGE_W, PAGE_H))
c.setTitle("Control box labels")


def cutbox(x, y, w, h, r=2.0):
    """Dashed cut line (the label itself has a thin solid border inside it)."""
    c.saveState(); c.setStrokeColor(colors.grey); c.setLineWidth(0.3); c.setDash(2, 2)
    c.roundRect(x * mm, y * mm, w * mm, h * mm, r * mm); c.restoreState()


def border(x, y, w, h, lw=0.8, r=1.5, inset=0.8):
    c.saveState(); c.setStrokeColor(colors.black); c.setLineWidth(lw)
    c.roundRect((x + inset) * mm, (y + inset) * mm, (w - 2 * inset) * mm, (h - 2 * inset) * mm, r * mm); c.restoreState()


def text(x, y, s, size=8, bold=False, align="l", color=colors.black):
    c.setFillColor(color); c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    {"l": c.drawString, "c": c.drawCentredString, "r": c.drawRightString}[align](x * mm, y * mm, s)


def swatch(x, y, name, w=7.0, h=3.4):
    base, stripe = CORE[name]
    c.saveState(); c.setLineWidth(0.4); c.setStrokeColor(colors.black)
    c.setFillColor(base); c.rect(x * mm, y * mm, w * mm, h * mm, fill=1, stroke=0)
    if stripe is not None:
        c.setFillColor(stripe)
        if base == colors.white:
            c.rect((x + w * 0.25) * mm, y * mm, (w * 0.5) * mm, h * mm, fill=1, stroke=0)  # white wire with a coloured band
        else:
            c.rect(x * mm, (y + h * 0.35) * mm, w * mm, (h * 0.3) * mm, fill=1, stroke=0)
    c.setFillColor(colors.white); c.setFillAlpha(0)
    c.rect(x * mm, y * mm, w * mm, h * mm, fill=0, stroke=1); c.restoreState()


def warning_triangle(cx, cy, size):
    """ISO 7010 style electrical hazard: yellow triangle, black border, black bolt."""
    h = size * 0.866
    pts = [(cx - size / 2, cy - h / 3), (cx + size / 2, cy - h / 3), (cx, cy + 2 * h / 3)]
    p = c.beginPath(); p.moveTo(pts[0][0] * mm, pts[0][1] * mm)
    for q in pts[1:]: p.lineTo(q[0] * mm, q[1] * mm)
    p.close()
    c.saveState(); c.setFillColor(colors.HexColor("#ffd400")); c.setStrokeColor(colors.black); c.setLineWidth(1.4)
    c.setLineJoin(1); c.drawPath(p, fill=1, stroke=1)
    k = size / 100.0   # bolt, drawn in a 100-unit box
    bolt = [(8, 56), (-14, 20), (-2, 22), (-10, -6), (16, 28), (4, 26)]
    b = c.beginPath()
    b.moveTo((cx + bolt[0][0] * k * 0.55) * mm, (cy + (bolt[0][1] - 18) * k * 0.55) * mm)
    for dx, dy in bolt[1:]:
        b.lineTo((cx + dx * k * 0.55) * mm, (cy + (dy - 18) * k * 0.55) * mm)
    b.close(); c.setFillColor(colors.black); c.drawPath(b, fill=1, stroke=0); c.restoreState()


# ---------------------------------------------------------------- A: terminal schedule
AX, AY, AW, AH = 15, 205, 128, 72
cutbox(AX, AY, AW, AH); border(AX, AY, AW, AH)
text(AX + AW / 2, AY + AH - 7, "TERMINALS", 11, True, "c")
text(AX + AW / 2, AY + AH - 11.4, "24 V AC and signal to the dampers (remote box); 5 and 6 are jumpered", 6.3, False, "c")
cols = [AX + 3, AX + 12, AX + 52, AX + 78, AX + 100]   # No., function, core, to-FTCU swatch+text
text(cols[0], AY + AH - 17, "No.", 6.5, True); text(cols[1], AY + AH - 17, "Function", 6.5, True)
text(cols[2], AY + AH - 17, "Core in cable", 6.5, True); text(cols[3] + 9, AY + AH - 17, "At the damper (Lindab)", 6.5, True)
c.setLineWidth(0.5); c.line((AX + 2) * mm, (AY + AH - 18.5) * mm, (AX + AW - 2) * mm, (AY + AH - 18.5) * mm)
rows = [
    ("1", "Mains earth (PE)", "-", "-"),
    ("2", "24 V AC  (G)", "orange", "red"),
    ("3", "24 V AC  (G0)", "orange/white", "white"),
    ("4", "Signal GND (DAC GND)", "green", "grey"),
    ("5", "0-10 V  SUPPLY damper", "blue/white", "pink"),
    ("6", "0-10 V  EXTRACT damper", "brown/white", "pink"),
]
y = AY + AH - 26
for n, fn, core, dmp in rows:
    text(cols[0] + 1.5, y, n, 12, True, "c", colors.black)
    text(cols[1], y + 0.4, fn, 7.8, True)
    if core == "-":
        text(cols[2], y + 0.2, "-", 7)
    else:
        swatch(cols[2], y - 0.5, core); text(cols[2] + 8.2, y + 0.2, core, 7)
    if dmp == "-":
        text(cols[3] + 9, y + 0.2, "-", 7)
    elif dmp == "grey":
        c.saveState(); c.setFillColor(colors.HexColor("#9a9a9a")); c.setStrokeColor(colors.black); c.setLineWidth(0.4)
        c.rect(cols[3] * mm, (y - 0.5) * mm, 7 * mm, 3.4 * mm, fill=1, stroke=1); c.restoreState()
        text(cols[3] + 9, y + 0.2, "grey (GND)", 7)
    elif dmp == "pink":
        c.saveState(); c.setFillColor(colors.HexColor("#f4a6c0")); c.setStrokeColor(colors.black); c.setLineWidth(0.4)
        c.rect(cols[3] * mm, (y - 0.5) * mm, 7 * mm, 3.4 * mm, fill=1, stroke=1); c.restoreState()
        text(cols[3] + 9, y + 0.2, "pink (AIN)", 7)
    else:
        swatch(cols[3], y - 0.5, dmp); text(cols[3] + 9, y + 0.2, dmp + (" (24 V)" if dmp == "red" else " (G0)"), 7)
    c.setStrokeColor(colors.lightgrey); c.setLineWidth(0.3); c.line((AX + 2) * mm, (y - 3.2) * mm, (AX + AW - 2) * mm, (y - 3.2) * mm)
    y -= 7.4
text(AX + 3, AY + 3.2, "Transformer: 230 V AC in / 24 V AC 10 VA out.   Fuse 1 A time-delay (T), in the live.", 6.3)
text(AX + AW - 3, AY + 3.2, "Updated 2026-12-12", 6, False, "r")

# ---------------------------------------------------------------- B: mains warning
BX, BY, BW, BH = 15, 40, 78, 38
cutbox(BX, BY, BW, BH); border(BX, BY, BW, BH, 1.2)
warning_triangle(BX + 14, BY + BH / 2 + 0.5, 18)
text(BX + 28, BY + BH - 9, "WARNING", 12, True)
text(BX + 28, BY + BH - 15, "230 V AC inside this box", 8, True)
text(BX + 28, BY + BH - 20.5, "Isolate the supply before opening", 7)
text(BX + 28, BY + BH - 25.5, "Fuse: 1 A time-delay (T), in the live", 7)
text(BX + 28, BY + BH - 30.5, "Mains and 24 V wiring share", 7)
text(BX + 28, BY + BH - 34.5, "this box: keep them apart", 7)

# ---------------------------------------------------------------- C: gland tags
GX, GY = 100, 40
tags = [("CAN to Q", "Mini CAN Unit, 4 cores"), ("DAMPERS cable 1", "in use: terminals 2 - 6"), ("DAMPERS cable 2", "spare, not connected")]
for k, (t1, t2) in enumerate(tags):
    gy = GY + (2 - k) * 13.2
    cutbox(GX, gy, 54, 12); border(GX, gy, 54, 12, 0.6)
    text(GX + 27, gy + 6.4, t1, 9, True, "c"); text(GX + 27, gy + 2.6, t2, 6.5, False, "c")

# ---------------------------------------------------------------- D: CAN colours
DX, DY, DW, DH = 15, 158, 78, 40
cutbox(DX, DY, DW, DH); border(DX, DY, DW, DH, 0.6)
text(DX + DW / 2, DY + DH - 6.5, "CAN CABLE (to the Q)", 9, True, "c")
text(DX + DW / 2, DY + DH - 10.5, "connect colour to colour; never power from USB", 6, False, "c")
text(DX + DW / 2, DY + DH - 13.5, "while this is on the Q's 12 V", 6, False, "c")
for k, (col, fn) in enumerate([("red", "12 V (HV)"), ("black", "GND"), ("white", "CAN_L"), ("yellow", "CAN_H")]):
    yy = DY + DH - 19.5 - k * 5.2
    swatch(DX + 8, yy - 0.7, col, 9, 3.6); text(DX + 20, yy, col, 7.5, True); text(DX + 38, yy, fn, 7.5)

# ---------------------------------------------------------------- E: software
EX, EY, EW, EH = 100, 154, 95, 44
cutbox(EX, EY, EW, EH); border(EX, EY, EW, EH, 0.6)
text(EX + 4, EY + EH - 6.5, "SOFTWARE  (UC1)", 9, True)
for k, (t, b) in enumerate([("Fan level 3 = 10 V to both dampers;", False), ("any other level, or no CAN for 30 s = 0 V.", False),
                            ("Leave the Q in Auto after any manual test.", True), ("Service WiFi: hold the screen button 2.5 s", False),
                            ("(on for 15 min).", False)]):
    text(EX + 4, EY + EH - 12 - k * 3.9, t, 6.8, b)
text(EX + 4, EY + 9.5, "Firmware: zehnder-q-dampers   v2026.11.29", 7.2, True)
text(EX + 4, EY + 4.2, "Flashed: ____ / ____ / ________   by ________", 7.2)
QS = 24 * mm
d = Drawing(QS, QS); widget = qr.QrCodeWidget(DOCS_URL); b = widget.getBounds()
widget.barWidth = QS; widget.barHeight = QS; widget.qrVersion = None
d.add(widget); renderPDF.draw(d, c, (EX + EW - 28) * mm, (EY + 9.5) * mm)
text(EX + EW - 16, EY + 5.6, "project docs", 6.2, False, "c")
text(EX + EW - 16, EY + 2.6, "(GitHub)", 5.8, False, "c")

# ---------------------------------------------------------------- scale bar + notes
c.setLineWidth(0.8); c.setStrokeColor(colors.black)
c.line(15 * mm, 30 * mm, 65 * mm, 30 * mm); c.line(15 * mm, 28.8 * mm, 15 * mm, 31.2 * mm); c.line(65 * mm, 28.8 * mm, 65 * mm, 31.2 * mm)
text(68, 29.5, "= 50 mm: measure it. Print at 100 %, not 'fit to page'.", 6.5)
text(15, 22, "Cut along the dashed lines. Print on self-adhesive label paper, or laminate before cutting.", 6.5)
text(15, 18.5, "Wire colours are as built (docs/din-rail-mount.md); regenerate with mounts/lid_labels.py after any change.", 6.5)
c.showPage(); c.save()
print("wrote", OUT)
