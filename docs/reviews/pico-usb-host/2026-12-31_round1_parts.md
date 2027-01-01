# Parts / footprints / fab outputs, pico-usb-host, review round 1, 2026-12-31

## Verdict
**Nothing stops the board order.** No MUST-FIX. All three module footprints match the makers' data (positions, pin order, side, not mirrored).
Gerbers and drills are identical to a fresh export. Two SHOULD-FIX, both in the shopping list, not in the copper: U1 is out of stock at
Pololu, and the screw / spacer line describes parts that are marginal or hard to buy.

## MUST-FIX
None.

## SHOULD-FIX

### S1. U1 (Pololu 2585) is out of stock; README says "stock number not stated". VERIFIED
- Where: README "Parts", row U1; `parts.csv` row U1.
- Saved page `ds/pol2585.html`: `data-available-stock='0'`, `"availability":"OutOfStock"`. Live page 2026-12-31: button reads "Backorder", no restock date.
- For comparison U2 (5713): `data-available-stock='500'`, `"InStock"`, button "Add to cart". README says "stock number not stated" there too.
- Consequence: the board can be ordered, but U1 may not be available to fit, or to lay on the 1:1 print that the README requires before ordering.
  Pololu's alternative usb07b uses another connector and a smaller board (page 2585), so it cannot be assumed to fit this footprint.
- Fix: record stock 0 / 500 with the date. Get a 2585 from a distributor (Pololu lists 64; their stock was not checked) or backorder it, and
  have it in hand before ordering the board.

### S2. Screw / spacer line in `parts.csv` is not good enough to buy from. Geometry VERIFIED, availability SUSPECTED
`parts.csv`: "screw M2 x 10 with nut, head and nut 4 mm or less, spacer 2.5 mm long". `gen_pcb.py` line 11: "nut or spacer up to 4 mm".

| Item | Room at the Pico screw | Part as specified | Result |
|---|---|---|---|
| Screw head, hole beside pin 1 (20.7, 74.9) | 1.96 mm from hole centre to the micro-USB body (measured in Pico datasheet figure 3, scaled on the 11.4 mm dimension) | radius up to 2.00 (ISO 7045 M2, dk max 4.0) | 0.04 overlap at maximum size; hole play is only 0.05 |
| Spacer, both Pico holes | 1.92 mm to the plastic of the 20-pin header (4.8 - 1.61 - 1.27) | outer diameter not stated. 4 mm: radius 2.00 | 0.08 overlap with a close-fitting bore or a 4 mm hex part. A loose 2.7 mm bore can shift 0.35 and fits |
| Spacer length | header plastic is 2.54 | 2.5 mm | Listings found for M2 are 2 and 4 mm (Pololu 1970, 1971: 4 mm OD, 2.7 mm ID) and 2 and 3 mm (Zoro). No 2.5 mm one found in a short search |
| With sockets under the Pico | 8.5 socket + 2.54 header = about 11.0 | "longer spacer there" | The screw must be longer too: 1.0 + 11 + 1.6 + 1.6 (nut) = 15.2 mm. M2 x 10 does not reach |

- Consequence: screw head presses on the micro-USB shell, spacer does not go in, or the Pico is bent when a 2 mm spacer is tightened against 2.54 mm header plastic.
- Fix, text only: "head 3.8 mm or less; spacer 2.5 to 3 mm long, outer diameter 3.8 mm or less, or 4 mm with a bore of 2.5 mm or more; with sockets:
  spacer 11 mm, screw M2 x 16". With 3 mm spacers, screw down first and solder after. Correct the comment in `gen_pcb.py`.
- README assembly step 5 says only "Two M2 screws": add the spacer there.

## NOTE

### N1. Nut corner can touch the pin 1 joint on the underside. Geometry VERIFIED, effect SUSPECTED
- Hole (20.7, 74.9) to the edge of pad U3.1 (GP0): 2.34 mm. Hole (9.3, 27.9) to U3.21 (GP16): 2.40 mm.
- M2 nut, 4 mm across flats: corner radius 2.16 (e min 4.32, DIN 934) to 2.31, plus 0.10 screw play in the 2.2 mm hole = up to 2.41.
- Matters only if the screw is connected to something: whether the ring around the Pico's hole is on a net is not stated in the datasheet.
- Fix: turn the nut with a flat towards the pin, or use nylon nuts. No layout change needed.

### N2. Gap U1-U2 is smaller than the worst-case module tolerance. VERIFIED
- U1 ends at y = 13.97, U2 starts at 14.48: 0.51 mm. Pololu gives both board edges +/-0.3 mm, so worst case -0.09 mm.
- Both sit at the same height (2.54 mm). U2-U3 is 0.50; U2 takes 0.3 of it, the Pico's edge tolerance is not stated.
- Unlikely, and it would be FR4 edge against FR4 edge. The planned 1:1 check with real modules covers it. Fix if it happens: file the edge.

### N3. C1: the "B" suffix is a different lead form. VERIFIED from distributor listings
- EEU-FR1C221: 6.3 x 11.2 mm, 2.5 mm pitch, 0.13 ohm at 100 kHz, 455 mA. Fits the footprint.
- EEU-FR1C221**B**: listed with 5 mm lead spacing. Needs the leads bent for this footprint.
- Fix: add "not the B suffix (5 mm)" to `parts.csv`. Height 11.2 mm is the tallest part on the board and is not in the README.

### N4. Parts table is incomplete against AGENTS.md section 5. VERIFIED
- Section 5 asks for maker, part number, shop, price, status and date. C1, JP1, J1 / J2 and the OTG adapter have "any" and no price; screws, nuts,
  spacers, the 20-pin and 4-pin headers and the charger are in `parts.csv` only. `parts.csv` has no price, status or date column.
- C1's size comes from a search result, not the datasheet (README "Sources" says so itself); section 3 asks for the datasheet.

### N5. Back legend: "GP0" runs into a via at (15.0, 75.5). VERIFIED
- The via hole lies within 0.2 mm of the text. Still readable. Only text that touches a via; no text is within 0.15 mm of a pad. DRC does not report this
  (silkscreen checks are off). Fix: move the via to x = 14.5 or drop it.

## Parts
| Ref | Part | Exists / status | Stock | Fits footprint |
|---|---|---|---|---|
| U1 | Pololu 2585 | active, $4.95 | **0, backorder** | yes |
| U2 | Pololu 5713 S9V11E2F5 | active and preferred, $4.95 | 500 | yes |
| U3 | Raspberry Pi Pico | shop listing not found by SKU, taken from the user | not checked | yes |
| C1 | Panasonic EEU-FR1C221 | listed by several distributors | not checked | yes, not the B version |
| JP1, J1, J2, headers | generic 2.54 mm | generic | - | yes, 1.0 mm hole for a 0.64 mm square pin (0.91 diagonal) |
| Screws, spacers | M2 | generic | - | see S2 |

## Checked and found fine
**U1**, against drill guide, dimension drawing and STEP
- STEP holes: GND (1.27, 1.27) and (1.27, 3.81), VBUS (19.05, 1.27) and (19.05, 3.81), 1.02 mm; screws (2.54, 11.43) and (17.78, 11.43), 2.18 mm.
  The board has the same positions after the y flip, 1.0 and 2.2 mm.
- Connector up and facing the edge: GND left, VBUS right, as in the photo and the isometric view. Not mirrored.
- The included 1x10 header gives the four pins needed.

**U2**, against drawing 0J2303, drill DXF and STEP
- Four holes at 2.54 pitch, 1.27 from the pin edge, 1.65 from both sides, 1.02 mm. Board: same.
- Parts side up with the pins on the left: VOUT, GND, VIN, EN from the top. Agrees with the component-side photo, the bottom photo and the labels in the
  drawing. Legend OUT / GND / IN / EN is right.

**U3**, against Pico datasheet figures 3 and 4
- Rows 17.78 apart, 1.61 and 1.37 from the edges, 20 x 2.54; screw holes 4.8 / 2.0 from the edges, 11.4 apart. Board: same.
- Turned 180 degrees, USB at the far end: pin 1 bottom right, pin 40 bottom left. All 40 nets follow the datasheet pinout.
- J1 and J2 carry the same net as the Pico pin beside them, all 40. Back legend correct, all 40.

**C1, JP1**: pad 1 = 5V at "+"; jumper has 1.2 mm or more to U2 and about 1.6 mm to C1.

**Stack-up**
- U1 and Pico 2.54 mm up; U2 top at 6.6 mm. Screw M2 x 10 through 1.0 + 2.5 + 1.6 + nut 1.6 = 6.7 mm: long enough, about 3.3 mm sticks out.
- USB-C mouth 1.1 mm and micro-USB mouth 1.3 mm beyond the board edge, so plug bodies stay clear of the carrier and of the screw heads.
- Second rows: 1.27 mm between two 2.54 mm wide bodies, 0.93 mm from header body to the Pico's edge.

**Fab outputs**
- Fresh export with the project's settings: all 9 gerber / drill files and the job file identical apart from dates.
- Zip holds the 7 gerbers and 2 drill files, identical to the folder. The job file is left out, as `export.sh` intends.
- Drill: 122 plated (92 pads + 30 vias; 0.4, 0.8, 1.0 mm) and 4 non-plated 2.2 mm. Equal to the board.
- Outline 30.0 x 76.9 mm. Fresh DRC: 0 violations, 0 unconnected, 0 parity. Same as the committed report.
- `print-1to1.pdf`: A4, drawn at true size (30.1 x 77.0 mm including the 0.1 mm line), identical to a fresh export.
- `parts.csv` covers all 7 designators plus headers, screws, adapter and charger.

## Could not be checked
- Real modules on the print; real header and socket dimensions (2.54 and 8.5 mm are the usual nominal values).
- Distributor stock of 2585. Panasonic's own datasheet for C1. The user's shop listing for the Pico.
- Body size of the OTG adapter: no part is named.
- Net of the copper ring around the Pico's screw holes.

## Sources
Pololu 2585 and 5713 (saved pages, and live 2026-12-31), 1970, 1971; drawings, DXF and STEP in `ds/pololu`; Pico datasheet pages 6 and 7;
ISO 7045 (M2 dk) and DIN 934 (M2 nut) values from search results for the standard and a Farnell / Multicomp datasheet; EEU-FR1C221 and
EEU-FR1C221B from Arrow, Future Electronics, RS and LCSC listings (search results).
