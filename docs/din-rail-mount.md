# DIN-rail mount (3D printed)

A printable plate that holds the **M5Stack Unit DAC2**, the **Unit Mini CAN** and the **AtomS3R + Atomic ToUnit
Base** stack on a TS35 DIN rail. It needs no screws: the plate has hooks that grip the rail and four solid pegs
that push into the LEGO-Technic-style holes in the M5 units.

Files are in [`mounts/`](../mounts/):

| File | What it is |
|---|---|
| `din_carrier.stl` | the plate, ready to slice (64 x 69 x 17.5 mm) |
| `din_carrier.py` | the generator that makes it; every dimension below is a named constant at the top |
| `preview_front.png`, `preview_section*.png` | pictures of the layout and of the hook cross-section |
| `c14_cutout_template.pdf` / `.py` | 1:1 A4 paper template for the fused C14 inlet cut-out (see [Enclosure](#enclosure-mains-and-extra-low-voltage-in-one-box)) |
| `c14_drill_guide.stl` / `.py` | printable guide with a 3.5 mm / 4 mm drill hole at each corner of the cut-out |
| `mains_wire_retainer.stl` / `.py` | screw-down retainer with two snap clips for the transformer's mains input wires; the STL is in print orientation |

Built and tested in **PETG**: it printed without problems and the units and the rail clip fitted on the first
complete print.

## Layout

The ToUnit Base plugs straight into the DAC2's Grove socket, so the two sit **end to end**, one above the other
across the rail (DAC2 below with its terminal block at the bottom, the S3R stack above it). The Mini CAN Unit sits
beside the DAC2 in a second column. Each M5 unit has two through-holes, 16 mm apart across its width, so the plate
has **two pegs per unit**: four in the DAC2/base column and two for the Mini CAN.

## Dimensions that matter (and how they were found)

| Item | Value | Source |
|---|---|---|
| Rail | TS35 x 7.5, **1.0 mm** steel, 4 mm flange | measured on the rail in use |
| Hole spacing across a unit | 16.0 mm | M5Stack's CAD (`m5stack/M5_Hardware`) |
| Hole line to the Grove end | 12.0 mm (DAC2, Mini CAN) | M5Stack's CAD |
| Base hole line to its plug | 4.0 mm, so the two hole lines are **exactly 16.0 mm apart** | see below |
| Peg | 4.9 mm diameter, 8 mm tall | peg test pieces printed and tried by hand |

**The 16.0 mm line spacing was found by trying it.** Caliper measurements of the DAC2 plugged into the base gave
15.95 mm between the two hole lines; a plate with 15.95 mm twisted the base slightly on the Grove connector. At
16.0 mm the pair pushes on with no twist. If you change the plate or print on a different printer and see a unit
twisting, suspect this spacing first.

## Printing

- **Material: PETG** (ABS/ASA or nylon also fine). **Not PLA**: it creeps under the constant load of the hooks and
  is brittle.
- **Orientation:** the rail side down, pegs pointing up. The design is self-supporting: the hooks have a 45 degree
  roof instead of a flat bridge (a flat roof drooped and closed the gap onto the rail), so the only overhang left
  is a few 1.5 mm strips beside the hook arms. No supports are needed.
- Suggested: 0.2 mm layers, 3-4 perimeters, 40 % or more infill. Tested with a 0.4 mm nozzle.

## Fitting

1. **Slide the plate onto the rail from one end** (take an end stop off first). The hooks are rigid on both edges,
   so it cannot be clipped on from the front.
2. Push each unit straight onto its two pegs. Plug the DAC2 into the ToUnit Base first, then press the pair onto
   the four pegs together.
3. Keep the DAC2's cable and terminal block clear of the rail's mounting holes.

## Changing it

Edit the constants at the top of `din_carrier.py` and regenerate:

```bash
pip install numpy trimesh manifold3d shapely mapbox_earcut scipy networkx rtree matplotlib
python3 mounts/din_carrier.py
```

The script prints whether each mesh is watertight and how much unsupported overhang is left. For a **1.5 mm
(heavy) rail** change `FLANGE_T` (untested). Rail-clip clearances are `CLR` and the 0.5 mm play under the flange.

## Remaining checks

- The ToUnit Base's DIP switches (switches 5 and 2 on, SDA = GPIO5 and SCL = GPIO6) are
  verified on a real base; see the [hardware doc](hardware-and-pitfalls.md#atomic-tounit-base-m5stack-a161---replacing-the-soldered-dac-pins).
- Mains and extra-low-voltage parts now share **one box** (see below). The earlier plan was two boxes; the combined
  box replaced it, so this plate sits on the same rail system as the mains parts and the separation has to be kept
  by layout and barriers.

## Enclosure: mains and extra-low voltage in one box

Everything lives in one **RS PRO 201-0193** ABS enclosure (IP65, 250 x 160 x 90 mm outside, about 225 x 129 mm
inside, 84 mm maximum assembly height). The retainer below screws onto one of the mounting bosses in the box floor.

**Mains side (primary)**

- **Fused C14 inlet**, Multicomp Pro JR-101-1F, in the box wall. Cut-out **27.0 (+0.3 / -0) x 31.0 mm** with two
  3.5 mm holes 36.0 mm apart on the centre line; the fuse door is at one of the 27 mm edges, so leave room to open
  it. Mark and drill with `c14_cutout_template.pdf` (print at 100 %, check the 100 mm scale bar) or print
  `c14_drill_guide.stl` and drill the four corners, then join the holes with a file.
- The **fuse (1 A) is in the live**. Wire colours: **brown = L, blue = N, green/yellow = earth** (to an earth terminal
  block on the rail).
- **Wago TopJob S** rail-mount terminals replaced the earlier screw-type rail blocks (owner's description; the
  exact part numbers are not recorded here).
- **Transformer: Comatec TBD2 010 24 P2** on a 35 mm rail (two modules wide): mains in, 24 V out, Class II
  (double insulated, **no earth connection on it**), SELV, IP20. Input terminals (N, L) are at one end and the output
  at the other, so the primary and secondary wires are at opposite ends. The datasheet asks for at least **8 mm**
  between primary and secondary wiring.
- The transformer's mains terminals are shrouded; a screwdriver can still reach the screws (that is how they are
  tightened). The push-on crimps used on the wires are fully insulated.

**Mains wire retainer.** `mains_wire_retainer.stl` screws onto the floor boss to the left of the transformer (4 mm
thread-cutting screw, 4.3 mm clearance hole, 8.4 mm counterbore) and holds the transformer's brown and blue input
wires in two snap clips (2.3 mm wires; 2.6 mm bore, 2.0 mm snap opening, 1.5 mm walls) so they stay against the
box wall and cannot wander over to the low-voltage section. It is an **extra** restraint: the terminations still
have to be sound. Print it in PETG for your own box; use a **UL 94 V-0 flame-retardant filament** (check the
tested wall thickness against the 1.5 mm walls) if the unit is supplied to anyone else. It was printed in PETG
with the pad on its 12 mm wide side so the clip bores are vertical; the STL is already in that orientation.
Changing the dimensions: edit the constants at the top of `mains_wire_retainer.py` and run it (needs
`pip install manifold3d numpy`).

**Extra-low-voltage side (secondary)**: the DIN plate above (DAC2, ToUnit Base + AtomS3R, Mini CAN Unit) and the
24 V transformer output, which also powers the Lindab FTCU damper controllers.

**Cable entries** (box as in the rotated photo, mains inlet on the left): the **CAN cable to the Q leaves through
the gland at the bottom right**; the **damper cables enter at the top right**, using both glands there.

**Damper wiring.** Each damper's FTCU is wired to a **remote box close to the dampers**. Two cables run from the
remote box to this box (the two top-right glands); **only one is in use so far**, the other is a spare. In the
remote box the two FTCUs' 24 V AC supplies are joined onto one pair, their input grounds onto one core, and each
FTCU's AIN (AI1) onto its own core.

**Terminal schedule** (marker strip on the Wago TopJob S block; owner's description, 2026-12-12):

| Terminal | Function | Core in the cable to the remote box | At the FTCUs (Lindab premounted cable) |
|---|---|---|---|
| 1 | Earth (green/yellow block) | - | - |
| 2 | 24 V AC from the transformer | orange | red (24 V, AC G) or white (GND, AC G0): **not recorded which** |
| 3 | 24 V AC from the transformer | orange/white | the other of red / white |
| 4 | Signal ground, from the DAC GND | green | grey (GND, system neutral) of both FTCUs |
| 5 | AI1 | blue/white | pink (AIN) of one FTCU |
| 6 | AI1 | brown/white | pink (AIN) of the other FTCU |

The FTCUs' own 8-core cable (Lindab, 2021-02-16 technical data) is: **red = 24 V (AC G), white = GND (AC G0), yellow =
+B and brown = -A (Modbus RS485), grey = GND (system neutral), green = AO1, blue = AO2, pink = AIN**. Only red,
white, grey and pink are used here; yellow, brown, green and blue (Modbus and the analogue outputs) are not
connected. Which terminal (5 or 6) corresponds to which damper is not recorded.

**Terminals 5 and 6 are linked by a jumper in this box**, so both dampers' AI1 inputs share the one DAC
channel 0 output (the firmware drives channel 0 only; channel 1 stays at 0 V) and always get the same voltage.
Splitting them later (to drive the dampers separately from channel 1) means removing the jumper and wiring
channel 1 to one of them, and the firmware would also need to drive channel 1.

**Open items (not yet confirmed - do not assume)**

- **DAC GND and the FTCUs' 24 V return.** The FTCUs are powered from this transformer (owner, 2026-12-12). There is
  **no separate wire from the DAC GND to the transformer's 24 V return**, and the dampers still work, so the
  reference is probably made at the FTCU end by the signal cable's GND wire (grey) to the FTCU's system neutral.
  Not measured: meter AC and DC between the DAC GND and the transformer's 24 V return to confirm they sit at the
  same potential. See the common-reference item in the [hardware doc](hardware-and-pitfalls.md#not-yet-checked-on-site-uc1).
- **Transformer load.** The TBD2 010 24 P2 is **10 VA (0.41 A at 24 V)**. The owner's figure for the dampers is
  2 VA each (4 VA, 40 %). Lindab's data gives each FTCU's power as **2 W (damper sizes 100-315 mm) or 3 W (400-630
  mm)**, and says to size the supply for wiring at **3 VA (100-315 mm) or 5 VA (400-630 mm)**. For two dampers that is 6 VA
  (60 %) for sizes up to 315 mm, but **10 VA (no margin) for two 400-630 mm dampers**. Record the damper sizes.
- This is a one-off build, not a certified assembly. The mains side should be checked by a competent person before
  it is energised in service.
