# Parts / footprints / fab outputs: usb-c-pd, round 3 (commit da250eb, 2026-12-25)

## Verdict
**Nothing in this area stops the order.** 0 MUST-FIX, 0 SHOULD-FIX, 2 NOTE. All round 2 changes in this area are in place and correct.
Gerbers, drills and zip belong to the committed board. The README's own gate (a real Waveshare module on the 1:1 print) stays open.

JLCPCB assembly checks (LCSC BOM, CPL, basic/extended, Economic PCBA) **do not apply**: README Phase 5 "No assembly service", owner's requirement R2/R7,
no BOM or CPL in `hw/out/fab/`. Done instead: makers' parts, shops, dimensions, hand assembly.

## MUST-FIX
None.

## SHOULD-FIX
None.

## NOTE
### N1. The shop calls the right Waveshare version "SMD version"
- Where: `hw/out/fab/parts.csv` rows U2 / U3 (`export.sh`, `SHOP`), README parts table. Both say "without header and terminal", SKU 29035.
- VERIFIED: the product page's option list is "SMD version" = 29035 ($2.99) and "with header and terminal" = 29036 ($3.49). The words "without header" are not an option name.
  The maker's drawing shows the bare module with both edge pads and the through holes this board uses.
- Consequence: on a through-hole-only project the buyer may avoid "SMD version" and take 29036, which has header and terminal already soldered and does not fit.
- Fix: `export.sh`, `SHOP["U2"]`: "waveshare.com SKU 29035, option \"SMD version\" (bare module, has the through holes)". Same words in the README table.

### N2. LED1 outline is closer to its pads than JLCPCB's legend rule
- Where: LED1 at (29.7, 23.0), stock KiCad arcs, widened to 0.15 mm by `prep_lib.py`. Legend to pad opening 0.106 mm at pad 1, 0.136 mm at pad 2. JLCPCB: 0.15.
- VERIFIED. DRC does not show it (legend checks set to ignore in `mkpro.py`).
- J1 is similar: its two outlines overlap by design, so lines run up to the pad openings (0 mm). The export already cuts them there.
- Consequence: cosmetic. JLCPCB may trim the line ends. No legend on any pad in the files.
- Fix: none needed. If wanted, shorten the LED1 arcs in `prep_lib.py`.

## Parts
JLC numbers and stock are for reference only (JLC parts API, read today). Basic / Economic columns: not applicable, nothing is assembled by JLCPCB.

| Ref | Part | Status 2026-12-25 | Footprint against source |
|---|---|---|---|
| U1 | Adafruit 5807 | $5.95, in stock, not discontinued (Adafruit API) | equal to the board file |
| U2, U3 | Waveshare DC5-36-TO-DC3V3-5, SKU 29035 | $2.99; page data marks it as saleable, no stock figure | equal to the drawing; real module not checked |
| J1 A | JST B4B-XH-A | C144395 (LF)(SN): 335345 | equal to the datasheet |
| cable | JST XHP-4 | C495659 (-R): 20557; C493084 (-BK): 20110 | - |
| cable | JST SXH-001T-P0.6 | C140573: 918998 | AWG 28 to 22 |
| J1 B | Phoenix 1715747 | C5443561: 2063 | equal to the maker's drawing; 17.5 A |
| J1 B | DORABO DB128V-5.08-4P | C2915641 (-GN-S): 122017 | fits, 16 A (UL) |
| D1 | 1N5232B, DO-35 | C7497636 (1N5232BPF): 679; C895243: 2 | lead 0.55 max, hole 0.8 |
| R1, LED1, pin header, screws, spacers | generic | not checked, no part number | KiCad stock pads / see below |

## Round 2 changes in this area

| Row | Change | Result |
|---|---|---|
| 1 | Terminal holes 1.6, pad 2.6 | Correct. Finished 1.52 at worst; largest allowed pin 0.8 x 1.2 has a diagonal of 1.44. Ring 0.50. DB129VG asks for 1.70 but its pin still fits |
| 1 | Conditions in `parts.csv` / README | Correct: DB128V pin 0.8 x 1.0, body 5.0 / 5.2 beside the pins; DB129VG 5.6; Phoenix 5.2 |
| 1 | End tab beside LED1 | The DB128V tabs are on the LED1 side. Worked out from the drawing, the nearer one passes the LED flange by about 0.5 mm, so cutting is normally not needed. "If it is in the way" in `parts.csv` is right |
| 2 | JST holes 1.0 | Correct. Finished 0.92 to 1.13, post diagonal 0.905. Ring 0.35 |
| 3 | 0.6 mm at pads of D1, R1, U3 pin 3, J1 pin 1 | Measured 0.600 or more on both layers at all of them |
| 12 | "-" of LED1 | 0.249 mm from the pad, readable, no contact with "5V^" |
| 11 | Ring rule 0.20 | In `mkpro.py` and `.kicad_pro` |
| 13 | M2 fallback | In `parts.csv` and step 5. U1's holes are 2.5 (board file) |
| 15 | Waveshare stock | In the README table |

Side effects of the drill changes: none. Smallest hole-to-hole distance is 0.60 mm (two VIN vias), smallest between pad holes 1.16 mm (JLCPCB: 0.45).

## Checked and found fine
**Fab outputs**
- Fresh export from the committed board: all 10 files in `gerber/` identical apart from dates. Zip = directory without the `.gbrjob` (not needed).
- Full rebuild from the generators in scratch: XOR area 0.00000 mm2 on copper, mask, legend and outline. Drills, `parts.csv`, footprints and `.kicad_pro` identical.
- Drills: 32 x 0.4, 4 x 0.8, 2 x 0.9, 30 x 1.0, 4 x 1.6 plated; 2 x 2.7 non-plated. Total 74, same as the board.
- 42 mask openings per side = 40 pads + 2 screw holes; vias covered.
- Fresh DRC with zone refill 0 / 0 / parity 0, ERC 0.
- `print-1to1.pdf`: pixel-identical to a fresh one; board 34 x 58.5 mm on the page, new drill sizes included.

**README Phase 5 minima, measured again on real shapes**

| Item | Measured | JLCPCB limit (page read today) |
|---|---|---|
| Copper spacing | 0.30 | 0.10 |
| Via hole to copper | 0.50 | 0.20 |
| Pad hole to copper | 0.65 | 0.28 |
| Copper to edge | 0.50 | 0.20 |
| Via ring | 0.20 | 0.18 |

All README figures are correct. The copper table also matches a fresh `checks.py` run.

**Footprints**
- U1: six holes, two screw holes and outline equal the Eagle file; V+ and GND on the right nets; not mirrored.
- U2 / U3: pitch, row distance and centring measured on the drawing agree; "+" side correct on both rows with the parts facing up.
- J1: pin 1 = 5V at the same end in both patterns. Terminal wires leave over the right edge.
- D1: pad 1 = cathode = VIN = "K". LED1: square pad = cathode = GND.
- Bodies: JST to R1 0.3 mm; terminal with 5.6 mm behind the pins to R1 0.05 mm (known limit).
- Pin count 24; screw M2.5 x 10 is long enough (1.6 + 2.5 + 1.6 + nut).

## Could not be checked
- Fit of a real Waveshare module (known open item), and its real stock.
- Generic parts without a part number.
- LED1 flange size: 3.9 mm taken from the KiCad footprint.
- Electrical values, charger table and the method of `checks.py`: other reviewers' areas.
