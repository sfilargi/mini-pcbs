# usb-c-pd: JLCPCB Basic-part substitutions (commit bb4fe6b, 2026-12-25)

## Verdict
**Nothing here stops the order.** There is no JLCPCB-assembled BOM, so there is no Extended part to replace. No Basic substitution is possible within the owner's rules: the Basic library has 351 parts, all SMD.
One SHOULD-FIX found while checking the "or any" alternatives: the terminal holes of J1 are too small for the most common generic 4-way terminals. It is best fixed before ordering, because it changes a drill size.

## Scope check
- No assembly, VERIFIED: README "Phase 5" ("No assembly service"); `AGENTS.md` section 5 (no BOM / CPL, no LCSC numbers); `design.py` sets `lcsc=None` for every part; `hw/out/fab/` holds only gerbers, drills and `parts.csv`; all 7 footprints are through-hole.
- Class, stock and eligibility for Economic PCBA therefore do not affect this order. The catalogue data below is information for buying loose parts.

## MUST-FIX
None.

## SHOULD-FIX
### S1. J1 option B: "or any" terminal admits parts whose pins do not fit the 1.3 mm holes (VERIFIED from makers' drawings)
**Where:** `parts.csv` row "J1 option B" (from `export.sh`), README parts table. J1 terminal pads at board x 29.4, y 3.06 / 8.14 / 13.22 / 18.3: drill 1.3, pad 2.6.

The text asks for 3 A or more and at most 5.6 mm of body behind the pins (condition added in adf7749). It says nothing about pin size. JLCPCB's hole tolerance is +0.13 / -0.08 mm, so a 1.3 mm hole can be 1.22 mm.

| Terminal (all Extended) | JLC stock | Pin, mm | Pin diagonal | Maker's hole | Body behind pins | In 1.3 mm |
|---|---|---|---|---|---|---|
| [DB128V-5.08-4P](https://jlcpcb.com/partdetail/DORABO-DB128V_5_08_4P_GNS/C2915641) C2915641 | 122017 | 0.80 x 1.00 | 1.28 | 1.6 | 5.0 or 5.2 | 0.02 nominal, none at the lower tolerance |
| DB128L-5.08-4P C2827883 | 14002 | 0.80 x 1.05 | 1.32 | 1.6 | 5.0 or 5.1 | no |
| DB129VG-5.08-4P C2981774 | 972 | 0.80 x 1.20 | 1.44 | 1.7 | 5.6 or 5.0 | no, although it meets the written condition |
| XY128V-A-5.08-4P C22450485 | 1738 | 0.80 x 0.90 | 1.20 | not stated | not dimensioned | just |
| HX-HB612-5.08-4P C49577282 | 802 | 0.50 x 0.90 | 1.03 | 1.4 | 4.2 or 4.1 | yes |
| DB127S / KF127S-5.08-4P C2997521 / C2974926 | 801 / 1142 | 0.50 x 1.00 | 1.12 | 1.4 | 6.0 | pins yes, body too deep |

**Consequence:** the owner buys a common terminal that meets the listed condition and cannot insert it without filing pins or drilling plated holes.

**Fix, one of:**
1. `prep_lib.py`: set the drill of the four terminal pads to 1.6 before the JST pads are appended; keep the 2.6 pad (ring 0.5 mm). Rebuild. Copper outlines do not change. The Phoenix part still fits, with more play.
2. No board change: in `export.sh` and the README, replace "or any" by "Phoenix 1715747, or one with pins of at most 1.2 mm across the diagonal".

With either, also add "check the end tabs": DB128V / DB128L / DB129VG have tabs of 0.57 to 0.65 mm on the end that faces LED1. The J1 outline ends at y 20.84 and the LED1 body starts at y 21.07. Whether a tab meets the LED is SUSPECTED only; it depends on the tab's position across the body.

## NOTE
### N1. No Basic replacement exists for any discrete part (VERIFIED)
Full listing read from the parts API: 351 Basic parts, 0 through-hole. The 1235 Preferred Extended parts include through-hole bridge rectifiers and one P600 TVS; none can serve as D1, R1, LED1, J1 or a header.

| Ref | Part found | Class | JLC stock | LCSC stock / minimum / price | Fit for this board |
|---|---|---|---|---|---|
| D1 | [1N5232BPF](https://jlcpcb.com/partdetail/ST_Semtech-1N5232BPF/C7497636) C7497636 | Extended | 679 | 660 / 20 / $0.022 | VERIFIED: 5.32-5.88 V at 20 mA, 5 uA at 3 V, DO-35, lead 0.5 max (hole 0.8) |
| D1 alt. | [BZX55C5V6](https://jlcpcb.com/partdetail/LGE-BZX55C5V6/C5158980) C5158980 | Extended | 2910 | 2820 / 20 / $0.017 | SUSPECTED, see N2 |
| D1 alt. | [BZX79C5V6TR](https://jlcpcb.com/partdetail/onsemi-BZX79C5V6TR/C895332) C895332 | Extended | 857 | 855 / 5 / $0.162 | SUSPECTED, see N2 |
| R1 | [MFR-25FTF52-680R](https://jlcpcb.com/partdetail/YAGEO-MFR_25FTF52680R/C1371615) C1371615 | Extended | 14299 | 14250 / 50 / $0.016 | VERIFIED: 680 ohm 1 %, 1/4 W, body 2.4 x 6.3, lead 0.55 (hole 0.8) |
| LED1 yellow | [204-10UYD/S530-A3-L](https://jlcpcb.com/partdetail/EverlightElec-204_10UYD_S530_A3L/C85160) C85160 | Extended | 103536 | 103520 / 20 / $0.042 | VERIFIED electrically: 2.0 V typ., 2.4 V max., 25 mA, 200 mcd at 20 mA |
| LED1 red | [204-10SURD/S530-A3-L](https://jlcpcb.com/partdetail/EverlightElec-204_10SURD_S530_A3L/C99771) C99771 | Extended | 421060 | 417400 / 50 / $0.033 | SUSPECTED: catalogue values only (2 V, 25 mA, 80 mcd); datasheet not obtained |
| J1 A | [B4B-XH-A(LF)(SN)](https://jlcpcb.com/partdetail/JST-B4B_XH_A_LF_SN/C144395) C144395 | Extended | 335351 | 335350 / 10 / $0.051 | VERIFIED: the design part, 3 A |
| J1 B | [Phoenix 1715747](https://jlcpcb.com/partdetail/PhoenixContact-1715747/C5443561) C5443561 | Extended | 2063 | 228 / 1 / $0.84 | the design part: MKDS 1,5/4-5,08, 17.5 A, 5.08 mm |
| Header 1x40 | [2.54-1*40P](https://jlcpcb.com/partdetail/2712-2_54_1_40PStraightpin/C2337) C2337 | Extended | 43000 | 42895 / 5 / $0.165 | VERIFIED: 0.64 square, 3 A, maker's hole 1.0 (board 1.0) |
| Cable contact | [SXH-001T-P0.6](https://jlcpcb.com/partdetail/JST-SXH_001T_P06/C140573) C140573 | Extended | 918998 | 918900 / 100 / $0.012 | VERIFIED: AWG 28-22 |
| Cable housing | [XHP-4-BK](https://jlcpcb.com/partdetail/JST-XHP_4BK/C493084) C493084 (black) | Extended | 20110 | 20110 / 10 / $0.090 | plain XHP-4 is not in the search results; red is C495659, 20557 |

- U1, U2 / U3: not in the library. All 784 "Adafruit" results have zero stock and none is the 5807; "DC5-36-TO-DC3V3-5" gives no result.
- **No substitution is recommended.** The specified parts are the right ones, and `parts.csv` needs no LCSC numbers under the project rules.

### N2. Alternative zeners for D1 ("any 5.6 V 0.5 W")
- Lit at 9 V: with 8.55 V in (-5 %), LED at 2.4 V and the zener at its maximum, the current is 0.40 mA with 1N5232B and 0.22 mA with BZX55C / BZX79C (6.0 V max.). Dimmer in the worst case, still conducting.
- At 15.75 V in: at most 12.6 mA; R1 0.11 W, D1 under 0.1 W. All fine.
- Dark at 5 V: the zener sees about 3.4 V (LED about 1.6 V near zero current). The datasheets limit leakage only at 3 V (1N5232B, 5 uA), 2 V (BZX79C, 1 uA) and 1 V (BZX55C, 0.1 uA). Missing evidence for the alternatives: leakage at about 3.4 V. 1N5232B is the best specified of the three; keep it as first choice.
- Do not take the well-stocked 1N4734A (C238924, 34987): DO-41 leads are up to 0.86 mm (Vishay drawing), the holes are 0.8. The "0.5 W" in `parts.csv` already excludes it.

### N3. R1 "any 1/4 W" holds for the chosen 15 V, not for 20 V in the worst case
README gives 0.22 W at 20 V. At 21 V (+5 %), with the zener at 5.32 V and the LED at 2.0 V: 20 mA and 0.28 W (own calculation). Only relevant if U1 is ever set to 20 V. Fix then: R1 = 1 k (0.19 W; about 1.4 mA at 9 V).

### Outside the owner's requirement (SMD, needs assembly)
- R1: Basic C17798 (0805, 680 ohm, 125 mW), stock 785343.
- LED1: Basic C2286 (0603 red), stock 8864824.
- D1: no Basic zener of any voltage; Preferred Extended C19077402 (BZT52C5V6, SOD-123), stock 2700310.
- J1 and headers: no Basic or Preferred connector.

## Checked and found fine
- Round 1 fixes in this area (adf7749): JST housing and contact rows present and correct; "red or yellow" LED is right; Phoenix 1715747 is the MKDS 1,5/4-5,08; 24 header pins is correct (U1 3 + 1, U2 and U3 10 each). The added terminal condition is incomplete: S1.
- `parts.csv` agrees with `design.py` and the board: 7 parts, all through-hole, on the top side.
- R1, D1 and LED1 holes against the leads of the parts above, where the datasheet gives the lead size.
- JST-compatible headers XH-4A (C37815, C2908602; Extended): 2.5 mm pitch, 0.63 / 0.64 mm pins, same outline within 0.15 mm. C2908602 states 3 A; the drawing of C37815 states no current.

## Could not be checked
- Pin size of the Phoenix part: not in the datasheet copy from the catalogue. The 1.3 mm drill comes from KiCad's footprint.
- Datasheet of the red LED C99771: the PDF retrieved was for a different maker's part and was not used.
- Lead size of the yellow LED C85160: not read from its drawing.
- Real parts in real holes.

## Sources (read 2026-12-25)
- JLCPCB parts API `selectSmtComponentList` (class, stock); LCSC product API (loose stock, minimum, price). Raw answers: `api/` beside this report.
- Makers' datasheets as linked from the JLCPCB listings: `ds/` and `ds/tb/` beside this report. Everlight yellow LED: everlighteurope.com DLE-0004826. JST XH: `C144395.pdf`.
- Hole tolerance: jlcpcb.com/capabilities/pcb-capabilities.
