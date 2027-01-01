# pico-usb-host rev B, review round 4: part substitutions (2026-12-31)

## Verdict
Nothing in the part choice stops the order. No MUST-FIX, no SHOULD-FIX, three NOTEs.
- D1 change is complete and holds against the datasheet.
- One useful Basic swap: C1, C2 as 22 uF (C45783), same 0805 pads. No board or stencil change.

Listings: `https://cart.jlcpcb.com/shoppingCart/smtGood/getComponentDetail?componentCode=<C number>`, datasheet link in `dataManualUrl`.
All stock, class and price figures read again today. Basic list pulled again: 351 parts.

## Round 3 changes checked
| Change | Result |
|---|---|
| D1 SMAJ6.0CA, C19077526 | In `design.py`, schematic (symbol D_TVS), board, netlist, `parts.csv`, README. Pads identical to round 3: 2.5 x 1.8 at (18.6, 10.2) VIN and (22.6, 10.2) GND. Datasheet: stand-off 6.0 V, breakdown 6.67 to 7.37 V, clamp 10.3 V at 38.8 A, no band on the bidirectional type, body 3.95-4.65 x 2.35-2.85, 4.70-5.30 over leads. JLC stock 161 033, $0.04 |
| README assembly steps 2 and 5 | Correct: either way round; the end beside R1 is VIN; diode test removed |
| Parts table heading, minimum quantities | Right except D1, see NOTE 2 |
| C456012 limits | In the README, agree with round 3 |

## Findings

### NOTE 1 - C1, C2: about 10 uF remain at 5 V, TI suggests at least 20 uF. VERIFIED (typical curves)
- Where: C1 (9.65, 12.5), C2 (9.65, 10.2), CL21A106KAYNNNE C15850. README parts table: "at least 20 uF in (datasheet 9.2.2.3.1)". That is the nominal value.
- SLVSA92C 9.2.2.3.2 says to choose a larger value or a higher voltage rating so that the required capacitance remains at the operating voltage.
- Samsung component library, typical change with DC bias at 25 C:

| Part | Role | 4.8 V | 5.0 V | 5.25 V | Left at 5 V |
|---|---|---|---|---|---|
| CL21A106KAYNNN, 10 uF 0805 | C1, C2 now | -48 % | -50 % | -53 % | 2 x = 9.9 uF |
| CL21A226MAQNNN, 22 uF 0805 | candidate | -49 % | -51 % | -53 % | 2 x = 21.4 uF |
| CL31A226KAHNNN, 22 uF 1206 | C3 to C5 | -36 % | -38 % | -40 % | 3 x = 40.9 uF |

- Consequence: small. TI's own test circuit uses the same kind of part (table 9-1: 2 x 10 uF, 16 V, X5R, 0805). Less margin for input ripple and load steps, not a fault.
- Candidate: **CL21A226MAQNNNE, C45783**, quantity 2, JLC **Basic**, stock 3.93 million, $0.05; LCSC stock 199 300, minimum 20. 22 uF, 25 V, X5R, +/-20 %, 0805. At -20 %: 17 uF.
- Price of the swap: 44 uF instead of 20 uF nominal at plug-in. That goes further past the 10 uF of USB 2.0 7.2.4.1, which decision D12 accepts for a charger.
- Fix, either one: fit C45783 (change `design.py`, `parts.csv`, README parts table and D12), or keep the part and write "20 uF nominal, about 10 uF at 5 V, as in TI's table 9-1".
- Output side is fine: -38 % is inside the -50 % of table 9-2, note 2. With -10 % tolerance: -44 %. C7 adds 220 uF, and TI sets no upper limit.

### NOTE 2 - README: LCSC minimum for D1 is 10, not 5. VERIFIED (LCSC API)
- Where: README line 61, "J3 and D1 5". The 5 belonged to the old C223993.
- C19077526: minimum 10, $0.041 each, LCSC stock 153 600. All other minimums in that line are right.
- Sum of one minimum order, jumper C5305 included: $8.56 instead of $8.80.
- Fix: "L1, C7 and D1 10, J3 5", "about $8.60".

### NOTE 3 - D1 leakage limit is 1.6 mA, not 800 uA. VERIFIED (datasheet)
- Where: my round 3 report, table in NOTE 1. The README states no leakage, so nothing in the design record is wrong.
- C19077526 datasheet, note 3 of the electrical table: for bidirectional types of 10 V and under the leakage limit is double. So 1.6 mA at 6 V.
- Consequence: none. At most about 8 mW at 5 V.

## Non-Basic parts and Basic replacements
| Ref | Part, JLC stock | Basic candidate | Result |
|---|---|---|---|
| U1 | C2876326, 4360 | TPS5430DDAR C9864 (271 856), XL1509-5.0E1 C61063 (236 239) | No. Only Basic switching converters, both step-down: no 5 V from 4.8 V |
| J3 | C283540, 19 252 | none | No Basic USB-C socket |
| L1 | C167920, 2316 | C1035, C1046 | No. 10 uH signal coils, 3 and 15 mA. Needed: 1 to 1.5 uH, 2.5 A |
| C7 | C338177, 40 950 | TAJB107K006RNJ C16133 (462 591) | No. 100 uF, 1.7 ohm: below 120 uF, not low-ESR |
| D1 | C19077526, 161 033 | P6SMB6.8CA C78395 (410 683, $0.05) | Works (5.8 V stand-off, 10.5 V clamp, bidirectional), but SMB package: new footprint and stencil. No gain over the present part |
| D1 | C19077526 | SMBJ6.5CA C7420377 (734 422) | Weaker: 11.2 V clamp, 0.8 V below the 12 V of U1. SMB package |

## Checked and found fine
- Basic class and stock: C27834 (3.0 million), C15850 (9.3 million), C12891 (1.5 million), C49678 (12.1 million).
- README stock and prices agree with the JLC API today. `parts.csv` agrees with `design.py`.
- Second sources in stock: C456012 (1.04 million), C167955 (766). Jumper C5305: 736 170.
- Soldering: only U1 has a fine pitch (0.5 mm) and a hidden pad. U1 has no other stocked source: TPS63061DSCT C134127 is at 0.
- The silkscreen of D1 keeps the end line of the KiCad footprint at x = 17.1. Harmless, both directions work.

## Not checked
- Fit of C19077526, C45783, C456012 and C167955 on a real board.
- Capacitance over temperature together with DC bias: the curves above are for 25 C.
- Height of C45783 against C15850: not read. Nothing on the board limits it there.
- Shops other than JLCPCB and LCSC.
