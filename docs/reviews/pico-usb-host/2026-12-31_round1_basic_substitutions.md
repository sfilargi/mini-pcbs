# Part substitutions, pico-usb-host, round 1 (2026-12-31)

Hand-soldered board: the question is "needlessly special parts, generic fit, drop-in modules", not JLC Basic class.
Coordinates: board frame, mm. Vendor pages read 2026-12-31.

## Verdict
Nothing stops the board order. No MUST-FIX, no copper change needed.
Two SHOULD-FIX, both in the parts list / README: U1 is out of stock and has no drop-in; the M2 hardware as specified does not fit at the Pico.

## SHOULD-FIX

### S1. U1 (Pololu 2585) is out of stock, and it is the one part without a drop-in. VERIFIED
- pololu.com/product/2585: structured data `availability: OutOfStock`, button "Backorder" (live page and the saved `ds/pol2585.html`). U2 (5713) reads `InStock`.
- README "Parts" says "active, backorders allowed, stock number not stated". True, but it hides that there is no stock.
- Alternatives checked from the makers' board files. None fits the holes:

| Module | Board, screws | Power holes, seen from above with the connector up | Fits? |
|---|---|---|---|
| Pololu 2585 (design) | 20.32 x 13.97, screws at (2.54 / 17.78, 11.43) | GND x = 1.27, VBUS x = 19.05, each at y = 1.27 and 3.81 | yes |
| Adafruit 4090, $2.95, in stock (rev B board file) | same outline size, **same screw positions**, holes 2.5 | one row at y = 2.54: GND x = 19.05, VBUS x = 16.51 | screws yes, pins no. Its GND falls midway between our two VBUS holes (23.89, 10.16 and 12.70) |
| SparkFun 15100 | 12.7 x 21.59, screw holes 3.3 | 1x6 row, GND and VBUS adjacent | no |

- Consequence: board ordered, no input module to solder on it.
- Fix: put "out of stock 2026-12-31" in the README and get U1 (Pololu backorder or a distributor) before ordering the board. Fallback without a board change:
  Adafruit 4090 on the same two screws, no pin header, two insulated wires: its VBUS to a "5V" hole of U1, its GND to a "GND" hole of U1. It has 5.1 k on CC too (distributor texts).

### S2. M2 hardware: "head and nut 4 mm or less, spacer 2.5 mm" does not fit at the two Pico screws. VERIFIED by dimensions
`parts.csv`, screw line. Screws (9.3, 27.9) and (20.7, 74.9); the two U1 screws have room.

| Item | Room at the Pico screw (radius) | Common part (radius) | Result |
|---|---|---|---|
| Head on top, USB end | 1.95 to the micro-USB shell (5.7 minus half of the 7.5 shell, scaled from Pico datasheet fig. 3). The Pico's own ring there is 3.8 diameter | pan head DIN 7985: 4.0 max / 3.7 min = 2.0 / 1.85. Socket cap ISO 4762: 3.8 = 1.9 | pan head can touch the shell, socket cap fits |
| Nut on top, USB end | 1.95 | DIN 934: 4.0 across flats, at least 4.32 across corners = 2.0 / 2.16 | does not fit. Nut must go under the board |
| Nut under the board | 2.34 to pad GP0, 2.41 to pad GP16, 2.29 to the ground copper (measured) | corner 2.16 to 2.31, plus 0.1 play in the 2.2 hole = up to 2.41 | a corner can reach pad GP0 and the edge of the ground copper. With a flat towards the pin: 2.1, clear |
| Spacer, Pico on headers | 1.92 to the plastic of the pin header (3.19 minus 1.27) | round nylon 4.0 outside, 2.6 or 2.7 inside (Pololu 1970, Zoro 13ME002) = 2.0 | fits only because the loose bore lets it shift 0.08. A threaded 4 mm hex standoff does not |

- Length 2.5 mm is the special part: the M2 nylon spacers found come in 2, 3, 4, 6, 8, 10 mm. No 2.5 mm one found.
- Sockets under the Pico (offered in `parts.csv`): stack = 8.5 socket + 2.54 header plastic + 1.0 Pico + 1.6 board + 1.6 nut = 15.2 mm. M2 x 10 is too short. Needs M2 x 16 and about 11 mm of spacer.
  Without sockets the stack is 6.7 mm, so M2 x 8 is enough too.
- Consequence: screw or nut seats on the USB shell, or a nut corner scrapes GP0 to ground. Not fatal, found at assembly.
- Fix, text only: "M2 x 8 or x 10, head 3.8 mm or less (socket cap), head on top, nut under the board with a flat towards the pins (nylon nut is safest);
  loose round nylon spacer, 4 mm outside or less, 3 mm long, pin headers raised 0.5 mm to match; with sockets: M2 x 16 and 11 mm of spacer". The 3 mm choice: see "could not be checked".

## NOTE

### N1. U2 has real drop-ins, the README does not say so. VERIFIED unless marked
Order on the board from the top: OUT, GND, IN, EN. Parts side up in every case.

| Module | Price, stock | Current | Fit |
|---|---|---|---|
| S13V15F5 (4084) | $12.49, in stock | 1.5 A | same order in OUT / GND / IN, EN hole empty. 8.9 x 12.1, covers y 14.22..23.12, 0.25 to U1. Parts below the board 1.4, header plastic 2.5: clear |
| S13V10F5 (4083) | $9.95, in stock | 1 A | same drawing |
| S13V20F5 (4085) | $17.95, in stock | 2 A | same drawing |
| S7V8F5 (2123) | $9.95, in stock | about 1 A | same four pins (SHDN = EN, may stay open), 11.4 x 16.5. About 0.1 to 0.4 to U1 and to the Pico: SUSPECTED, hole offset scaled from a photo |
| **S9V11F5 (2836)** | $6.95 | 1.5 A | **trap: looks the same, order reversed.** Parts side up it puts its VIN on OUT and its VOUT on IN |

- All cost more than the S9V11E2F5 ($4.95). The S13V types idle at 10 to 20 mA. The chosen part stays the right one; this is the fallback list.
- Fix, optional: one README line with the drop-ins and the S9V11F5 warning.

### N2. C1: not needlessly special, and not tied to Panasonic. VERIFIED
- Low-ESR is a requirement: USB 2.0, 7.2.4.1: "no less than 120 uF of low-ESR capacitance". 220 uF -20 % = 176 uF.
- Same size (6.3 x 11, pitch 2.5), fit directly: Rubycon 16ZLH220MEFC6.3X11, Rubycon 16YXJ220M6.3X11, Panasonic EEU-FR1A221 (10 V, same 0.13 ohm). EEU-FR1C221 confirmed in the Panasonic FR table: 6.3 x 11.2, lead 0.5, pitch 2.5.
- Common 8 mm size (e.g. EEU-FR1E221, 25 V, 8 x 11.5, lead 0.6, pitch 3.5) also fits: lead in the 0.8 hole, body x 0.5..8.5, y 15.75..23.75; 0.73 to JP1, 1.8 to U1, 0.5 inside the board edge.
  Bend each lead in by 0.5. It hides part of "ON=USB HOST".
- 10 mm does not fit: 0.5 over the board edge and 0.27 into JP1.
- General-purpose 220 uF / 16 V (Nichicon UVR, Rubycon PK) has the right size but is not sold as low-ESR: SUSPECTED unsuitable, impedance not looked up.
- Fix, optional: "any low-ESR 220 uF, 10 V or more, 6.3 or 8 mm" in `parts.csv`.

### N3. Headers and jumper are fully generic. VERIFIED
- Jumper "2 A or more": ordinary 2.54 shunts are rated 2.5 to 3 A (Adam Tech, TE, SparkFun 3 A; Amphenol 2.5 A). Load 0.83 A. Nothing special to buy.
- 0.64 mm square pins: diagonal 0.91, holes 1.0.
- The 1x10 header that comes with U1 is exactly enough for U1 (4 single pins), U2 (1x4) and JP1 (1x2). The separate 1x4 and 1x2 lines in `parts.csv` are then not needed.

## Checked and found fine
- Pad and hole sizes of all parts, read from the board file.
- U1 and U2 hole patterns against Pololu's drawings; U2 order against the photo of its labelled side.
- U3: standard part, no substitute needed.
- OTG adapter and charger: generic.

## Could not be checked
- Exact hole offset of the S7V8F5: no dimension drawing found.
- Length of the pin tails of a generic header under a 3 mm spacer. With 3.0 mm tails about 0.9 mm would show below the board (own calculation).
- Micro-USB shell width: scaled from the drawing. The printed 8 mm is the front flange, which lies outside the screw head.
- Socket height 8.5: from a listing (Kinghelm 1x20). Other makers differ.
- No-name USB-C breakouts and buck-boost boards (Amazon): no maker drawings, so no fit can be claimed.
- Adafruit 4090: the board file is rev B; the revision sold today was not confirmed.

## Sources
- pololu.com/product/2585, /5713, /2123, /2836, /4083, /4084, /4085, /1970; drawing 0J1856 (S13VxF5); `ds/` files
- github.com/adafruit/Adafruit-USB-C-Downstream-Breakout, github.com/sparkfun/USB-C-Breakout (.brd files); adafruit.com/product/4090
- Panasonic FR series PDF (copy at sy-dep-epc-lpc.web.cern.ch); RS and DigiKey listings for Rubycon
- DIN 934 table (westfieldfasteners.co.uk), DIN 7985A table (SparkFun PRT-28764), ISO 4762 M2 head (accu-components.com), zoro.com 13ME002
- Pico datasheet, section 2, figure 3; USB 2.0, 7.2.4.1
