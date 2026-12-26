# usb-c-pd: JLCPCB Basic-part substitutions, round 3 (commit da250eb, 2026-12-25)

## Verdict
**Nothing here stops the order.** 0 MUST-FIX, 0 SHOULD-FIX, 1 new NOTE (wording about the terminal's end tab).
The board has no JLCPCB-assembled BOM, so there is no Extended part to replace. No Basic part can be used within the owner's rules: all 351 Basic parts are SMD.

## Scope check
No assembly, VERIFIED:
- Board README, Phase 5: "No assembly service". `AGENTS.md` section 5: bare boards, no BOM / CPL, no LCSC numbers.
- `design.py` sets `lcsc=None` for every part. `hw/out/fab/` holds gerbers, drills and `parts.csv` only.
- All pads of all 7 footprints are through-hole.

Library class and Economic PCBA eligibility therefore do not affect this order. The catalogue data below only helps with buying loose parts.

## MUST-FIX
None.

## SHOULD-FIX
None.

## NOTE
### N1. The end-tab warning names the wrong terminal (VERIFIED on the makers' drawings, nominal sizes)
**Where:** board README, parts table, row "or J1": "The end tab of some makers (0.6 mm, e.g. DORABO DB128V) can touch LED1: cut it off". `parts.csv`, row "J1 option B", has the softer "if it is in the way".

Seen from the wire side, the tabs of DB128V are on the left end, which is the LED1 end on this board. They sit beside the round LED flange, not in front of it. Tab positions are scaled from the drawings; board coordinates in mm, LED1 centre (30.97, 23.0), flange diameter 4.0 +/-0.3 (Everlight C85160).

| Terminal | Tab nearest LED1 | Gap to flange, nominal | Gap, body +0.25 and flange 4.3 |
|---|---|---|---|
| DB128V (C2915641) | x 32.85-33.71, to y 21.41 | 0.46 | 0.16 |
| DB129VG (C2981774) | x 32.43-33.56, to y 21.49 | 0.10 | -0.22, touches |
| DB128L (C2827883) | on the other end | no tab here | no tab here |

- **Consequence:** the owner cuts a tab that is not in the way. No electrical effect.
- **Fix:** README: replace "e.g. DORABO DB128V" by "e.g. DORABO DB129VG" and "cut it off" by "cut it off if it does". `parts.csv` can stay.

### N2. No Basic replacement for any discrete part (VERIFIED, fresh catalogue data)
Full lists read from the parts API: 351 Basic parts, none through-hole. The 1235 Preferred Extended parts include leaded bridge rectifiers and one P600 TVS; none can serve as D1, R1, LED1, J1 or a header.

| Ref | Part | Class | JLC stock | LCSC stock / minimum / price | Fit for this board |
|---|---|---|---|---|---|
| D1 | [C7497636](https://jlcpcb.com/partdetail/ST_Semtech-1N5232BPF/C7497636) 1N5232BPF | Extended | 679 | 660 / 20 / $0.022 | VERIFIED: 5.32-5.88 V at 20 mA, 5 uA at 3 V, 500 mW, DO-35 |
| D1 alt. | [C5158980](https://jlcpcb.com/partdetail/LGE-BZX55C5V6/C5158980) BZX55C5V6 | Extended | 2910 | 2820 / 20 / $0.017 | SUSPECTED: 5.2-6.0 V at 5 mA; leakage given at 1 V only, so "dark at 5 V" is not proven |
| D1 alt. | [C895332](https://jlcpcb.com/partdetail/onsemi-BZX79C5V6TR/C895332) BZX79C5V6TR | Extended | 857 | 855 / 5 / $0.162 | SUSPECTED: 5.2-6.0 V; leakage given at 2 V only (catalogue), same gap |
| R1 | [C1371615](https://jlcpcb.com/partdetail/YAGEO-MFR_25FTF52680R/C1371615) MFR-25FTF52-680R | Extended | 14299 | 14250 / 50 / $0.016 | VERIFIED: 680 ohm 1 %, 1/4 W, body 2.4 x 6.3 |
| LED1 yellow | [C85160](https://jlcpcb.com/partdetail/EverlightElec-204_10UYD_S530_A3L/C85160) 204-10UYD/S530-A3-L | Extended | 103536 | 103520 / 20 / $0.042 | VERIFIED: 2.0 V typ., 2.4 V max., 25 mA; leads 0.5 at 2.54 pitch, flange 4.0 +/-0.3 |
| LED1 red | [C99771](https://jlcpcb.com/partdetail/EverlightElec-204_10SURD_S530_A3L/C99771) 204-10SURD/S530-A3-L | Extended | 421060 | 417400 / 50 / $0.033 | SUSPECTED: catalogue values only; the linked PDF is another maker's part |
| J1 A | [C144395](https://jlcpcb.com/partdetail/JST-B4B_XH_A_LF_SN/C144395) B4B-XH-A(LF)(SN) | Extended | 335351 | 335340 / 10 / $0.051 | VERIFIED: the design part, 3 A with AWG 22 |
| J1 B | [C5443561](https://jlcpcb.com/partdetail/PhoenixContact-1715747/C5443561) Phoenix 1715747 | Extended | 2063 | 228 / 1 / $0.840 | VERIFIED: the design part, 17.5 A, 5.2 mm of body behind the pins |
| J1 B alt. | [C2915641](https://jlcpcb.com/partdetail/DORABO-DB128V_5_08_4P_GNS/C2915641) DB128V-5.08-4P-GN-S | Extended | 122017 | 119525 / 5 / $0.417 | VERIFIED: 16 A (UL), pins 0.80 x 1.00, maker's hole 1.6, 5.0 mm behind the pins |
| J1 B alt. | [C2827883](https://jlcpcb.com/partdetail/DORABO-DB128L_5_08_4P_GNS/C2827883) DB128L-5.08-4P-GN-S | Extended | 14002 | 14000 / 5 / $0.390 | VERIFIED: 16 A (UL), pins 0.80 x 1.05, maker's hole 1.6, 5.0 mm behind the pins |
| Header 1x40 | [C2337](https://jlcpcb.com/partdetail/2712-2_54_1_40PStraightpin/C2337) 2.54-1*40P | Extended | 43000 | 42895 / 5 / $0.165 | VERIFIED: 3 A (catalogue) |
| Cable contact | [C140573](https://jlcpcb.com/partdetail/JST-SXH_001T_P06/C140573) SXH-001T-P0.6 | Extended | 918998 | 918900 / 100 / $0.012 | VERIFIED: AWG 28-22 |
| Cable housing | [C493084](https://jlcpcb.com/partdetail/JST-XHP_4BK/C493084) XHP-4-BK (black) | Extended | 20110 | 20110 / 10 / $0.089 | catalogue data; plain XHP-4 is not listed, red is C495659 (20557) |

- Every search for a zener, resistor, red LED, terminal, JST or header of the right through-hole type returned Extended parts only, none Preferred.
- U1, U2, U3: "Adafruit 5807" and "DC5-36-TO-DC3V3-5" return no result.
- **No substitution is recommended,** and `parts.csv` needs no LCSC numbers under the project rules.

### Outside the owner's requirement (SMD, needs assembly)
- R1: Basic [C17798](https://jlcpcb.com/partdetail/18486-0805W8F6800T5E/C17798), 0805, 680 ohm, 125 mW, stock 785313.
- LED1: Basic [C2286](https://jlcpcb.com/partdetail/Hubei_KENTOElec-KT0603R/C2286), 0603 red, stock 8864042.
- D1: no Basic zener; Preferred Extended [C19077402](https://jlcpcb.com/partdetail/hongjiacheng-BZT52C5V6/C19077402), BZT52C5V6, SOD-123, stock 2700310.
- J1 and headers: no Basic or Preferred connector.

## Round 2 changes in this area
| Row | Check | Result |
|---|---|---|
| 1, terminal holes | Board and `PTH.drl`: four holes of 1.6 at x 29.4, y 3.06 / 8.14 / 13.22 / 18.30; pad 2.6, ring 0.5. Smallest finished hole 1.52; pin 0.8 x 1.2 has a diagonal of 1.44, 0.8 x 1.05 has 1.32 | correct |
| 1, text | "pins up to 0.8 x 1.2 mm" and "5.6 mm behind the pins" agree with the drawings. DB129VG's maker asks for 1.7; the README says "1.6 to 1.7" | correct, except N1 |
| 2, JST holes | Four holes of 1.0, pad 1.7 x 1.95, ring 0.35. Smallest finished hole 0.92; JST asks for 0.9 +0.1 / 0, larger in hard board | correct |
| 3, 0.6 mm clearance | Measured on real shapes, both layers: at least 0.60 mm at D1, R1, U3 pin 3 and J1 pin 1 | correct |
| 16, R1 at 20 V | 21 V in, zener 5.32 V, LED 2.0 V: 20.1 mA, 0.275 W | "0.28 W" correct |
| Basic statement | "all JLCPCB Basic parts are SMD" | still true today |

Side effect of the larger drills: none found. Pad sizes did not change.

## Checked and found fine
- `parts.csv` against `design.py` and the board: same 7 parts. 24 header pins is right (U1 3 + 1, U2 and U3 10 each).
- Drill hits: 32 vias, 4 x 0.8, 2 x 0.9, 30 x 1.0, 4 x 1.6, 2 NPTH = 74. The 9 files in the zip are identical to the folder; only the KiCad job file is left out.
- D1 lead 0.55 max. (Vishay 85588) and R1 lead 0.55 +/-0.05 (Yageo) in 0.8 holes; LED lead 0.5 in 0.9.
- D1 text: 5.6 V at 20 mA, 5 uA at 3 V agrees with Vishay 85588.
- LED current with 680 ohm: 10.9 mA at 15 V, 12.7 mA at 15.75 V (R1 0.11 W). At 8.55 V with zener and LED at their maximum still 0.40 mA.

## Could not be checked
- Pin size of the Phoenix terminal: its datasheet gives only the 1.3 mm hole. It goes into 1.6 mm with more play.
- Red LED C99771: no datasheet of the right maker.
- LED1 fully dark at 5 V: the datasheets give no leakage limit at the 3 to 4 V the zener then sees. First board.
- Real parts in real holes.

## Sources (2026-12-25)
- JLCPCB parts API `selectSmtComponentList` (class, stock) and LCSC product API (loose stock, minimum, price), read today. Raw answers: `api/` beside this report.
- Datasheets linked from the listings above: DORABO DB128V, DB128L and DB129VG drawings; Phoenix 1715747 (C5443561); Everlight DLE-0004826; JST XH (C144395); Semtech (C7497636); LGE (C5158980). Vishay 85588.
- Hole tolerance +0.13 / -0.08: jlcpcb.com/capabilities/pcb-capabilities, read today.
