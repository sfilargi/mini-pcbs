# pico-usb-host rev B, review round 2: part substitutions (2026-12-31)

## Verdict
Nothing in the part choice stops the order. No MUST-FIX, no SHOULD-FIX, five NOTEs. The board does not change for any of them.
- R1, R2, C1-C5, C6 are JLC Basic already. Extended: U1, J3, L1, D1, C7.
- No Basic part or Basic circuit replaces U1, J3, L1 or C7. D1 has a Basic equivalent, but in a larger package.
- One listed part cannot be bought where the rest is bought: C7 (stock 0). A better drop-in part has 40 950 in stock.

Method: complete JLC Basic list (351 parts) and Preferred Extended list (1213 parts) pulled from the JLC search API on 2026-12-31, plus keyword searches in the full catalog. Stock = JLC API, same date.
Listing of any part: `https://cart.jlcpcb.com/shoppingCart/smtGood/getComponentDetail?componentCode=<C number>`.

## Findings

### NOTE 1 - C7: name a part that is in stock. VERIFIED
- Where: README parts table; `hw/out/fab/parts.csv` row C7; `design.py` C7 (EEU-FR1C221, C264061, stock 0).
- Drop-in: **Rubycon 16ZLH220MEFC6.3X11, C338177**, Extended, stock 40 950, $0.07, quantity 1.

| | EEU-FR1C221 (JLC data) | 16ZLH220MEFC6.3X11 (Rubycon ZLH datasheet) |
|---|---|---|
| Value | 220 uF 16 V, 20 % | 220 uF 16 V, 20 % |
| Impedance, 100 kHz, 20 C | 130 mohm | 94 mohm max. |
| Ripple, 100 kHz, 105 C | 455 mA | 540 mA |
| Size, pitch | 6.3 x 11.2, 2.5 mm | 6.3 x 11, 2.5 mm |

- At -20 %: 176 uF, above the 120 uF of USB 2.0 7.2.4.1. The board has 0.8 mm holes at 2.5 mm pitch: fits.
- Avoid variants with leads formed to 5 mm, such as NXB16V220M6.3*11 **5.0TP** (C3002425): electrically fine, but the suffix suggests formed leads (SUSPECTED).
- Consequence if left: a second shop for one capacitor. Fix: put C338177 in README, `parts.csv` and `design.py`.
- Basic: none. The Basic list has no aluminium electrolytic. Largest Basic capacitor suited to bulk use: TAJB107K006RNJ (C16133), 100 uF 6.3 V tantalum, 1.7 ohm. Two would be 180 uF at -10 %, but 1.7 ohm each is not low-ESR, and 6.3 V leaves little margin at up to 5.25 V. Rejected.

### NOTE 2 - J3: second source on the same footprint. VERIFIED (drawings), not fitted
- Where: J3, TYPE-C-31-M-17 (C283540), stock 19 252, $0.20. No reason to change; useful if it runs out.
- **SHOU HAN TYPE-C 6P, C456012**, Extended, stock 1 040 077, $0.04. Its land pattern against the pads on the board:

| mm | C456012 drawing | Board |
|---|---|---|
| Contact centres | +-0.50, 1.50, 2.70 | +-0.50, 1.52, 2.75 |
| Contact pad, from peg row (+ = towards edge) | -0.55 to +0.45 | -0.98 to +0.62 |
| Peg grid | 8.64 x 3.80 | 8.64 x 3.80 |
| Peg row to edge | 2.60 | 2.60 |
| Peg / slot | 0.80 x 0.30 | slot 1.2 x 0.6 |
| Order | B12 B9 A5 B5 A9 A12 | the same |

- Ratings: 3 A, 5 V (HRO: 5 A, 20 V). The board draws 1.9 A at most and is 5 V only. The 5 V rating is nominal, without margin for a 5.5 V source, so HRO stays the better first choice.
- No Basic or Preferred USB-C socket exists.

### NOTE 3 - D1: same part, Preferred and cheaper; Basic only in SMB. VERIFIED
- Where: D1, Littelfuse SMAJ5.0A (C83329), Extended, stock 43 959, $0.11. Available and easy to solder. No need to change.
- Same type, same SMA footprint: **SMAJ5.0A, C19077523**, Preferred Extended, stock 65 621, $0.04: 5 V stand-off, 6.4 V minimum breakdown, 9.2 V at 43.5 A, 400 W.
- Basic: **P6SMB6.8CA, C78395**, stock 410 683, $0.05: 5.8 V stand-off, 6.45 V minimum breakdown, 10.5 V at 58.1 A, 600 W. Below the 12 V operating limit of U1 (SLVSA92C 7.3). Leakage up to 2 mA at 5.8 V (datasheet: 1 mA, doubled for bidirectional types).
  - For: no polarity, so it cannot be placed the wrong way round. Against: SMB footprint (layout, paste and stencil change), 1.3 V more clamp voltage, no clamping at -0.7 V for negative swings.
- Also Basic: SMBJ6.5CA (C7420377), stock 734 422, 11.2 V clamp: only 0.8 V below the limit. Worse.

### NOTE 4 - L1: fallback on the same pads. VERIFIED (datasheet)
- Where: L1, FNR5020S1R0MT (C167920), Extended, stock 2 316. README figures agree with the cjiang table (26 mohm max., 4.1 / 5.0 A, 3.8 / 4.1 A).
- Same land pattern (2.3 / 1.4 / 4.2 mm, datasheet page 2): **FNR5040S1R5MT, C167955**, stock 766, 1.5 uH, 20 mohm max., saturation 6.3 A, heating 4.3 A, 4 mm high. 1.5 uH with 66 uF is a recommended pair (SLVSA92C table 9-2). The datasheet lists the N (30 %) version; the shop sells M (20 %).
- Current check, TI equation 5, 1.04 A out, 4.4 V in, 90 %, L -20 %: 1.45 A peak with 1 uH, 1.40 A with 1.5 uH. At the 2.5 A average limit of U1: 2.64 A. Both coils have margin.
- Basic: none. The only two Basic inductors are 10 uH signal types, 3 mA and 15 mA (C1035, C1046). The Preferred 1 uH (C1042) is 50 mA.

### NOTE 5 - JP1: the 2 A jumper has a stock part. VERIFIED (catalog rating)
- Where: `parts.csv` row JP1 asks for "a jumper for 2 A or more" without a part number. Many jumpers are sold without a current rating.
- **C5305** (open top, stock 736 170) or **C100114** (closed, stock 554 880), 2.54 mm, 3 A, $0.01. Extended.

## U1: no suitable Basic replacement
TPS63061DSCR, C2876326, Extended, stock 4 360, $2.38. Package and choice are user decisions. Limiting requirement: 5 V held from an input that can be below and above 5 V, about 1 A, high efficiency (R3, R4).

| Candidate | Class, stock | Why not |
|---|---|---|
| TPS5430DDAR C9864, XL1509-5.0E1 C61063 | Basic, 271 856 / 236 229 | The only Basic switching converters, both step-down: cannot make 5 V from 4.8 V |
| Linear regulators (AMS1117-5.0 and others) | Basic | Need headroom above 5 V |
| MC34063ADR2G C32078 (two-coil SEPIC) | Preferred, 59 604 | 1.5 A switch. 1.04 A out at 4.75 V in and 80 % needs about 2.4 A before ripple |
| XL6008E1 C73012 (SEPIC, TO-252-5) | Extended, 4 740 | Easy legs, 3.6 V in. But two coils and a Schottky whose drop alone costs about 8 to 11 % (0.4-0.55 V of 5 V): fails R4 |
| XL6019E1 C73018 (SEPIC, TO-263-5) | Extended, 51 146 | Minimum input 5 V |
| TX4401 C448641 / C448642 (MSOP-10 / ESOP-8) | Extended, 990 / 686 | Visible legs, synchronous. Absolute maximum 6 V on VIN and VOUT: D1 clamps at 9.2 V, so it would not protect it |
| LTC3440EMS C684780 (MSOP-10) | Extended, 444 | 600 mA, $8.60 |
| TPS63060DSCR C48567 | Extended, 2 234 | Same package, adjustable. Pin 8 (FB) is wired to 5 V here, so it is **not** a drop-in spare: needs a divider |

Any switching converter also needs a power inductor, and there is no Basic one. So no Basic-only circuit exists for this function.

## Checked and found fine
- Basic class and stock: C27834 (3.0 million), C15850 (9.3 million), C12891 (1.47 million), C49678 (12.1 million).
- README stock and price figures for U1, J3, L1, C1-C6, R1, R2, D1, C7 agree with the API today.
- Values against TI: 2 x 10 uF in, 3 x 22 uF out, 0.1 uF on VAUX, as in SLVSA92C table 9-1. TI itself uses 0805 16 V parts there; the board has 25 V parts, 1206 for the output.
- Hand soldering: everything except U1 is 0805 or larger, SMA, 5 x 5 mm with two wide pads, or contacts 1.0 mm apart. Nothing else is needlessly small.
- J3 pin order on the board agrees with the HRO drawing.

## Not checked
- Fit of C456012, C338177 and C167955 on a real board.
- Capacitance of C1-C5 at 5 V bias: no curve read. TI allows -50 % on the output (table 9-2 note 2).
- Stock at shops other than JLC / LCSC. JLC and LCSC stock can differ.
- EEU-FR1C221, LTC3440, XL6008E1, XL6019E1 and the jumpers: catalog data only, datasheets not read.

## Datasheets read
SLVSA92C; HRO TYPE-C-31-M-17; cjiang FNR series; SHOU HAN TYPE-C 6P (C456012); Rubycon ZLH (C338177); SamYoung NXB (C3002425); P6SMB (C78395); SMAJ (C19077523); TX4401 (C448642); USB 2.0 7.2.4.1. Links: field `dataManualUrl` of each listing.
