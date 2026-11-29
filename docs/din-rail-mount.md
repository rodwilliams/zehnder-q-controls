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

- The ToUnit Base's DIP switches (expected: switch 5 and switch 2 on, for SDA = GPIO5 and SCL = GPIO6) are
  unconfirmed on the real base; see the [hardware doc](hardware-and-pitfalls.md#atomic-tounit-base-m5stack-a161---replacing-the-soldered-dac-pins).
- Mains and extra-low-voltage parts are in **separate boxes** (see the site notes): this plate belongs in the
  control box, which carries ELV only.
