# pico-usb-host rev B, review round 5: part substitutions (2026-12-31)

## Verdict
Nothing in the part choice stops the order. No MUST-FIX, no SHOULD-FIX, two NOTEs.
- C1, C2 change is complete and does what it was made for.
- No remaining non-Basic part has a Basic replacement worth taking.

Listings: `https://cart.jlcpcb.com/shoppingCart/smtGood/getComponentDetail?componentCode=<C number>`, datasheet link in `dataManualUrl`.
Stock, class and price read again today (JLC and LCSC APIs). Basic list (351 parts) and Preferred list (1213 parts) pulled again.

## Changes since round 4
| Change | Result |
|---|---|
| C1, C2 = CL21A226MAQNNNE, C45783 | In `design.py`, schematic, netlist, `parts.csv`, README; board value 22uF. No C15850 left in the design files. JLC **Basic**, stock 3.93 million, $0.05; LCSC 199 280, minimum 20 |
| Capacitance at 5 V | Samsung curve read again: -51.3 % at 5.0 V, typical, 25 C. 2 x = 21.4 uF, README "about 21 uF" is right. TI suggests 20 uF (SLVSA92C 9.2.2.3.1). At the -20 % tolerance limit: 17 uF; not a fault, TI's test circuit has 2 x 10 uF nominal (table 9-1) |
| Same pads | Pads and nets of C1, C2 identical to round 4. Samsung catalog: 2.00 x 1.25, +/-0.15, height 1.40 max. The old part: +/-0.20, 1.45 max. So it fits at least as well |
| Rest of the board | All old pads identical, all 104 tracks and vias identical. New: AL1 to AL4, paste layer only |
| Price and minimum quantities | R 100, C6 50, C1 to C5 20, D1, L1, C7 10, J3 5: all right. One minimum order: $8.74, with jumper C5305 $9.24. README "about $8 to 9" holds |
| AL1 to AL4 in the parts list | Not in `parts.csv`, correct |

## Findings

### NOTE 1 - README, end of round 4: "order files unchanged" is no longer true. VERIFIED (files)
- Where: README lines 234-235: changed after round 4 are "the three rows above", and every gerber object and STL triangle "is the same as in round 4".
- Measured: `F_Paste.gbr` has 48 flashes, round 4 had 44 (four new ones of 2.2 mm). Each stencil STL has 2728 triangles, round 4 had 1948.
- Cause: the alignment openings (D13) came after that text.
- Consequence: documentation only. The record of what was reviewed is wrong.
- Fix: add D13 to the list, and write "except the alignment openings in the paste layer and the stencil files".

### NOTE 2 - C7 could be Basic ceramic capacitors. Optional, not recommended. SUSPECTED (typical curves only)
- Where: C7 (23.5, 20.3), C338177, Extended. Earlier rounds listed only the tantalum C16133 as a Basic candidate.
- Candidate: 4 x **CL31A107MQHNNNE, C15008**, 100 uF 6.3 V X5R 1206, JLC **Basic**, stock 867 376, $0.09; LCSC 240 870, minimum 10. Each from 5V to GND.
- USB 2.0 7.2.4.1 asks for 120 uF low-ESR. Samsung curve: -70.8 % at 5 V, so 29 uF each.

| | Typical | At the tolerance limits |
|---|---|---|
| C3 to C5 (-38 % at 5 V) | 41 uF | 37 uF |
| with 3 x C15008 | 128 uF | 107 uF, too little |
| with 4 x C15008 | 158 uF | 130 uF |

- Missing evidence: capacitance over temperature and ageing together with 5 V.
- Gain: no soldering by hand after reflow. Price: four more 1206 parts, new layout and stencil, only 1.05 V between 5.25 V and the 6.3 V rating.
- C7 itself is cheap ($0.07), in stock (40 950) and easy to solder. Keep it.

## Non-Basic parts and Basic replacements
"Preferred" = JLC Preferred Extended.
| Ref | Part, JLC stock | Candidate, stock | Result |
|---|---|---|---|
| U1 | C2876326, 4360 | Basic: TPS5430DDAR C9864 (271 851), XL1509-5.0E1 C61063 (236 241) | No. Step-down only: no 5 V from 4.8 V |
| U1 | | Preferred: TPS61040DBVR C7722 (72 793), MC34063ADR2G C32078 (59 599) | No. Switch limit 0.4 A and 1.5 A; over 2 A is needed for 1.04 A out. The other four Preferred converters are step-down |
| U1 | | Any circuit built from Basic parts | No. It needs a power inductor, and no Basic or Preferred one exists |
| J3 | C283540, 19 252 | none | No Basic or Preferred USB-C socket. Spare C456012: 1.04 million |
| L1 | C167920, 2316 | Basic: C1035 (424 574), C1046 (169 822). Preferred: C1042, 1 uH (52 395) | No. Rated 3, 15 and 50 mA; U1 drives up to 2.5 A average |
| C7 | C338177, 40 950 | C15008, see NOTE 2 | Possible, no gain |
| C7 | | TAJB107K006RNJ C16133 (462 581) | No. 100 uF, 1.7 ohm: not low-ESR |
| D1 | C19077526, 161 043, **Preferred** | P6SMB6.8CA C78395, Basic (410 683) | Works: 5.8 V stand-off, 10.5 V clamp. SMB package, so new footprint and stencil. No gain |
| D1 | | SMBJ6.5CA C7420377, Basic (734 548) | Weaker: 11.2 V clamp against the 12 V limit of U1. SMB package |

## Checked and found fine
- Basic class: R1, R2 C27834 (3.0 million), C1, C2 C45783, C3 to C5 C12891 (1.46 million), C6 C49678 (12.1 million). LCSC's own stock of C49678 is 4000, enough.
- README stock and prices agree with the JLC API. LCSC numbers and part numbers in `parts.csv` agree with `design.py`.
- Spares: L1 C167955 (766). U1 has no second stocked entry (TPS63061DSCT C134127: 0); the README says to take a spare.
- Hard to solder: only U1 (0.5 mm pitch, hidden centre pad). It is a user decision, and nothing easier does the job.

## Not checked
- JLCPCB's steel stencil ordering rules and the stencil geometry: left to the parts reviewer.
- Datasheets of the rejected candidates: catalog figures only. D1's datasheet was read in round 4 and the part is unchanged.
- Fit of any part on a real board. Shops other than JLCPCB and LCSC.
