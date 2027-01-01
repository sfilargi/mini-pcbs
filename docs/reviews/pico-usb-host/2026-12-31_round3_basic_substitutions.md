# pico-usb-host rev B, review round 3: part substitutions (2026-12-31)

## Verdict
Nothing in the part choice stops the order. No MUST-FIX, no SHOULD-FIX, four NOTEs. None changes the board.
- Round 2 changes in this area (D1, C7, second sources, jumper) are in the files and hold against the datasheets.
- Best opportunity: D1 as bidirectional SMAJ6.0CA, same pads, same figures. It cannot be fitted the wrong way round.
- R1, R2, C1 to C6 are JLC Basic. U1, J3, L1, C7 have no Basic replacement. D1 has one only in a larger package.

Method: Basic list pulled again from the JLC search API (351 parts). Preferred list (1213 parts) reused from round 2, same date; the candidates named here were read again. LCSC shop stock and minimum quantities from the LCSC product API.
Listings: `https://cart.jlcpcb.com/shoppingCart/smtGood/getComponentDetail?componentCode=<C number>`; datasheet link in the field `dataManualUrl`.

## Round 2 changes checked
| Change | Result |
|---|---|
| D1 SMAJ6.0A, C223993 | In `design.py`, schematic, board, netlist, `parts.csv`, README. Littelfuse datasheet: 6.0 V stand-off, 6.67 to 7.37 V breakdown, 10.3 V at 38.8 A, 800 uA. Below the 12 V of U1. Unidirectional, band = cathode = pad 1 = VIN at (18.6, 10.2), the left pad. JLC stock 13 590, $0.13 |
| C7 Rubycon C338177 | In `design.py`, schematic, board, netlist, `parts.csv`, README. Rubycon ZLH datasheet, 16 V table: 220 uF, 6.3 x 11, 94 mohm max., 540 mA. Legs 0.5 mm at 2.5 mm, board holes 0.8 at 2.5. At -20 %: 176 uF, above 120 uF. JLC stock 40 950, $0.07 |
| Second source J3, C456012 | Pads fit. Ratings incomplete in the README, see NOTE 2 |
| Second source L1, C167955 | cjiang page 2: FNR5020S and FNR5040S have the same land pattern (2.3 / 1.4 / 4.2), height 4.0 max. 1.5 uH with 66 uF is a marked pair in SLVSA92C table 9-2. JLC stock 766 |
| "TPS63060 is not a spare" | Correct: adjustable version, FB needs a divider |
| Jumper C5305 | In `parts.csv`. 3 A, JLC stock 736 170 |

## Findings

### NOTE 1 - D1: the bidirectional type removes the polarity hazard. VERIFIED (datasheet), not fitted
- Where: D1, (18.6 / 22.6, 10.2), SMAJ6.0A C223993. README assembly steps 2 and 5 exist because a reversed D1 shorts the charger.
- Candidate: **SMAJ6.0CA, C19077526**, quantity 1, Preferred Extended, JLC stock 161 033, $0.04.

| | SMAJ6.0A, Littelfuse | SMAJ6.0CA, C19077526 |
|---|---|---|
| Stand-off | 6.0 V | 6.0 V |
| Breakdown | 6.67 to 7.37 V | 6.67 to 7.37 V |
| Clamp | 10.3 V at 38.8 A | 10.3 V at 38.8 A |
| Leakage at 6 V | 800 uA | 800 uA |
| Body length x width, over leads | 3.99-4.60 x 2.40-2.79, 4.80-5.28 | 3.95-4.65 x 2.35-2.85, 4.70-5.30 |
| Direction | band = VIN | none |

- Loss: no clamp at one diode drop for negative swings. U1 allows only -0.3 V (SLVSA92C 7.1), so the unidirectional type does not guarantee that limit either.
- Board, paste and stencil stay. If taken: change `design.py`, `parts.csv`, README parts table, step 2 (no direction) and step 5 (the 0.6 V diode test no longer checks D1).
- If the unidirectional type stays: same figures, same pads, more stock: C19077525 (Preferred, 124 299, $0.04) or C364284 (MDD, 161 482, $0.04; catalog data only).

### NOTE 2 - J3 second source: "3 A" leaves out two limits. VERIFIED (drawing)
- Where: README, line "Second sources on the same pads", C456012.
- Its drawing says: power pins 3 A max., **ground pins 1.25 A**, other pins 0.25 A, working voltage **5 V max.**
- The drawing does not say whether 1.25 A is per pin or for both. Per pin: 2.5 A, enough. For both: below the 1.9 A used in `checks.py`, above the 0.96 A of the README's own budget for the Pico.
- 5 V max. is below the 5.25 V for which D1 was changed.
- Consequence: none for the board as specified; the HRO part is 5 A, 20 V. It matters only if the spare is bought.
- Fix: write "3 A, ground pins 1.25 A, 5 V max.: only if the HRO part is not available".
- Fit checked again: peg grid 8.64 x 3.80, 2.60 to the edge, pegs 0.80 x 0.30 in slots 1.2 x 0.6, contacts at 0.50 / 1.50 / 2.70 on pads at 0.50 / 1.52 / 2.75, same pin order.

### NOTE 3 - Parts table: stock is JLCPCB's, and LCSC sells minimum quantities. VERIFIED (LCSC API)
- Where: README "Parts (LCSC stock and price read 2026-12-31, one piece)". The figures come from the JLC API. The user buys at LCSC.

| Ref | README stock | LCSC stock | LCSC minimum | LCSC price each |
|---|---|---|---|---|
| U1 | 4360 | 4 360 | 1 | $2.39 |
| J3 | 19252 | 18 810 | 5 | $0.20 |
| L1 | 2316 | 2 310 | 10 | $0.10 (README $0.06) |
| C1, C2 | 9.3 million | 1.6 million | 20 | $0.02 |
| C3-C5 | 1.5 million | 133 400 | 20 | $0.06 |
| C6 | 12 million | 4 000 | 50 | $0.01 |
| C7 | 40950 | 40 810 | 10 | $0.07 |
| R1, R2 | 3 million | 1.26 million | 100 | $0.003 |
| D1 | 13590 | 13 590 | 5 | $0.13 |
| Jumper C5305 | - | 734 300 | 50 | $0.01 |

- Everything is available. One minimum order of these lines is about $8.80 without shipping (own sum). Spares of all but U1 come with it.
- Fix: heading "JLCPCB stock", and a column with the LCSC minimum.

### NOTE 4 - U1 is the only part without a spare source. VERIFIED (catalog)
- Where: U1, TPS63061DSCR, C2876326. The catalog has one other entry for the same chip, TPS63061DSCT (C134127), stock 0.
- No pin-compatible part with stock was found. The README already says to take a spare; one spare is $2.39.

## Extended parts and Basic replacements
| Ref | Part | Basic candidate | Result |
|---|---|---|---|
| U1 | C2876326 | TPS5430DDAR C9864 (271 856), XL1509-5.0E1 C61063 (236 229) | No. The only Basic switching converters, both step-down: no 5 V from 4.8 V. Basic linear regulators need headroom above 5 V. Every converter also needs a power inductor, and no Basic one exists |
| J3 | C283540 | none | No Basic or Preferred USB-C socket |
| L1 | C167920 | SDFL1608S100KTF C1035, SDFL2012S100KTF C1046 | No. 10 uH signal types, 3 and 15 mA. Needed: 1 to 1.5 uH, 2.5 A |
| C7 | C338177 | TAJB107K006RNJ C16133 (462 591) | No. 100 uF, 6.3 V, 1.7 ohm: not low-ESR. No Basic aluminium electrolytic |
| D1 | C223993 | P6SMB6.8CA C78395 (410 683, $0.05) | Works: 5.8 V stand-off, 10.5 V clamp, bidirectional. SMB package: footprint, paste and stencil change. SMAJ6.0CA gives the same benefit on the present pads |
| D1 | C223993 | SMBJ6.5CA C7420377 (734 422) | Weaker: 11.2 V clamp, 0.8 V below the 12 V of U1. SMB package |

## Checked and found fine
- Basic class and JLC stock: C27834 (3.0 million), C15850 (9.3 million), C12891 (1.5 million), C49678 (12.1 million).
- README stock and price figures agree with the JLC API today.
- `parts.csv`: part numbers, LCSC numbers and quantities agree with `design.py`.
- Ease of soldering: only U1 has a fine pitch (0.5 mm) and a hidden pad. All others are 0805 or larger, SMA, two wide pads, or contacts 1.0 mm apart.
- Reflow: HRO socket 260 C for 10 s; Littelfuse D1 260 C for 40 s; second-source socket 260 C for up to 20 s.

## Not checked
- Fit of C19077526, C456012 and C167955 on a real board.
- Capacitance of C1 to C5 at 5 V: no bias curve read. TI allows -50 % on the output (table 9-2, note 2).
- Shops other than JLCPCB and LCSC. Datasheets of C364284, C19077525 and the jumper.
