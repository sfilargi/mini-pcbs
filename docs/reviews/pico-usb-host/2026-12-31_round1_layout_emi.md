# Layout / EMI review, pico-usb-host rev A, round 1 (2026-12-31)

## Verdict
**Nothing in layout or EMI stops the order.** No MUST-FIX. One SHOULD-FIX (screw hardware at the Pico's USB end; text change only). Four NOTEs.

Coordinates: board frame, mm. Measured with pcbnew on the frozen `.kicad_pcb`, on real pad shapes and filled zones.

## Findings

### SHOULD-FIX 1: "head and nut 4 mm or less" does not fit the Pico screw at the USB end - VERIFIED
- Where: screw (20.7, 74.9), beside U3 pin 1. `out/fab/parts.csv` last M2 line (from `tools/export.sh:21`); `gen_pcb.py:11` comment "nut or spacer up to 4 mm, 0.3 mm margin".
- Top side: Pico datasheet fig. 3, measured at 600 dpi and scaled on the 11.4 mm hole spacing: micro-USB shell 7.49 wide, so its side is **1.95 mm** from the hole centre. The free circle drawn there is 3.8 mm. A 4.0 mm head has radius 2.00: it overlaps the shell by 0.05 and cannot sit flat.
- Back side: an M2 nut (ISO 4032) is 4.0 across flats but at least 4.32 across corners (wermac.org table), geometric maximum 4.62. Radius 2.16 to 2.31.
  - Nearest exposed pad is U3 pin 1 (GP0, square): edge **2.34 mm** from the hole centre.
  - The margin is 0.03 to 0.18, not 0.3. The 2.2 mm hole lets a 2.0 mm screw move another 0.1, so a corner can reach the pad or its solder.
- Consequence: tilted or stressed head against the USB shell. If the head touches the shell (ground) and the nut touches GP0, GP0 is shorted to ground. A corner case, but it needs only the parts the list asks for.
- Fix: in `export.sh` and README step 5:
  - head 3.8 mm or less, on the Pico side;
  - nut on the back with a flat towards pin 1, or a nylon nut;
  - correct the comment in `gen_pcb.py:11`.
- No copper change needed. The other three screws: nearest pad 2.41 mm at (9.3, 27.9), 6.78 mm at both U1 screws; U1's connector is 2.96 mm from its hole centres.

### NOTE 1: U1-U2 gap is smaller than the makers' edge tolerance - VERIFIED (numbers), SUSPECTED (that it will happen)
- U1 pin edge y = 13.97, U2 edge y = 14.48: nominal gap 0.51. Both Pololu drawings give board edge +/-0.3 and drill location +/-0.1. Edges alone, worst case: 0.51 - 0.6 = **-0.09**. Both boards sit at the same height (2.5 spacer, 2.54 header).
- U2-U3 is 0.50 nominal, 0.20 after U2's edge tolerance; the Pico's edge tolerance is not stated in fig. 3.
- README "Smallest gap between bodies 0.50" and the 0.2 limit in `floorplan.py` do not include these tolerances.
- Consequence: at worst an edge has to be filed. No electrical risk found.
- Fix: none needed if the 1:1 check with the real modules (already an open item) includes this gap. Otherwise move U2, U3, J1, J2 and the far edge 0.3 down.

### NOTE 2: "Pico W and 2 W would fit" is true for the pins, not for the radio - VERIFIED
- README parts table (U3) and the W column of the power budget. The Pico W antenna is at the end opposite the USB port, here y = 25.9 to 34.9, x = 8 to 22.
- On this board that area has ground over the bottom, VBUS and ground areas on top, and U2's edge 0.5 mm away.
- Pico W datasheet 2.2.1: 14 x 9 mm cutout for the antenna, anything close to it "in any dimension" reduces it, place it on the edge of a board. Its wireless section: "putting metal under or close by the antenna can reduce its performance".
- No effect on the chosen non-wireless Pico (R6).
- Fix: add to that README line "W / 2 W: fits, but the antenna lies over copper and beside U2; expect reduced range".

### NOTE 3: the ground rows of the load table hide the real peak - VERIFIED
- README Phase 4 table, column "Highest load (99.9 % of the copper is below)"; `checks.py` `np.percentile(J[far], 99.9)`.
- The ground nets have 135 281 grid links, so 0.1 % leaves out about 135 of them, which is where the peak is: the spokes of U2's ground pad. Same solver, true maximum outside the pads, at 1.5 A:

| Path | README | Maximum | Where |
|---|---|---|---|
| VIN | 0.61 | 0.63 | (15.4, 20.9) |
| 5V | 0.85 | 1.10 | (12.0, 17.3) |
| VBUS | 0.78 | 1.18 | (7.6, 74.5) |
| Ground, U2 to U1 | 0.23 | **1.07** | (15.6, 18.9), bottom |
| Ground, Pico to U2 | 0.22 | **1.21** | (15.6, 18.9), bottom |

- All are far below the script's own limit of 4 A/mm, so the copper is fine. The gate would miss a real neck in ground.
- Fix: return and print `J[far].max()` as well, and update the table.

### NOTE 4: back label "GP0" touches a via hole - VERIFIED
- Text x 15.05 to 17.78, y 74.90 to 76.06; via (15, 75.5), drill 0.4. One letter edge prints over the tented hole. Cosmetic.
- Fix: move the via to (15.6, 74.26), free on both sides, between the GP0 and GP1 labels.

## Checked and found fine
- **DRC** re-run with refilled zones and schematic parity: 0 / 0 / 0.
- **Converter:** the hot loop, switch node and feedback are on U2. No switch node or feedback net reaches this board. Solid bottom ground under the whole module.
- **U2 and U1 orientation:** U2 left side from the top VOUT, GND, VIN, EN matches Pololu's photo turned by 180 degrees. U1 GND left, VBUS right matches photo and drawing.
- **Input and output loops:** VIN, 5V and VBUS are top areas over uncut bottom ground. Bottom ground is one piece, 1770 mm2, no tracks on that layer.
- **U2 ground pad:** bottom only, 2 spokes, 1.53 mm of copper in total (the other two sides are blocked by neighbouring pads). Enough: 1.07 to 1.21 A/mm at 1.5 A, and in use the pin carries only the difference between output and input current.
- **Ground islands:** top ground has 14 pieces. Each one holds at least one plated ground pin that also joins the bottom. None floats.
- **Thermal relief:** all other ground pads have 4 spokes of 0.8 per layer, except C1 pin 2 on top (2).
- **Stitching:** 30 ground vias, 0.8 / 0.4, all covered by mask (F.Mask has 96 openings = 92 pads + 4 screw holes).
- **C1:** on U2's side of JP1 as in D3. C1 to pin 40 costs about 12 mV at 1.5 A (1.2 + 10.4).
- **README drops:** all five values reproduced (2.8, 1.2, 10.4, 1.3, 2.6 mV).
- **USB data:** no D+ / D- on this board. TP2 and TP3 under the Pico clear the carrier by the 2.54 mm header; a 4 mm spacer at the screw stays about 2 mm from TP3.
- **Pin tracks:** straight, 3.81 mm, top only. AGND stays separate. No switching net beside GP26 to GP28.
- **Screw keep-out:** nearest copper area 2.29 mm from all four screw centres; README says 2.3.
- **Plugs:** connectors overhang 1.1 (USB-C) and 1.3 mm (micro-USB); nothing on the carrier stands in front of them.
- **JP1:** 1.05 mm to U2's outline area and 1.25 mm to C1's. The jumper can be pulled upwards.
- **Silkscreen:** no text on a pad or over the edge. C1 "+", JP1 and U2 pin labels are on the right side.
- **Heat:** about 0.45 W in U2 at 5.2 W and 92 %, in free air above the board. No copper needed for it.

## Could not be checked
- Real module outlines, screw heads and plug housings (needs the parts).
- Conducted or radiated noise of U2, and VBUS at the USB device during plug-in (needs the first board).
- Pico shell position comes from the datasheet drawing (own measurement on it, about +/-0.05 mm); there is no printed dimension from hole to shell.
- M2 head diameters by standard were not looked up; the finding uses the 4 mm the parts list allows.
