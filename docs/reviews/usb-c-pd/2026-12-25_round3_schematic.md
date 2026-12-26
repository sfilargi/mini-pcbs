# Schematic / circuit function review, round 3: usb-c-pd rev A, commit da250eb

## Verdict
**Nothing in the schematic or circuit function stops the order.** 0 MUST-FIX, 0 SHOULD-FIX, 2 NOTE. Both are README assembly text; no netlist, footprint or gerber change.

JLCPCB assembly does not apply (`AGENTS.md` section 5, board README phase 5: bare board, hand-soldered). No LCSC BOM, CPL or Basic/Extended check; the parts were checked against makers' data. No MCU, firmware, crystal or op-amp in the design.

## Findings

### MUST-FIX
None.

### SHOULD-FIX
None.

### NOTE

**N1. The short check in step 9 cannot see a solder bridge from net PD_A.** Topology and gaps VERIFIED, consequence calculated. Incomplete part of the round 2 row 3 change.
- Where: README Assembly step 9. Net `/PD_A` = D1 pin 2 (22.5, 14.46) and R1 pin 1 (22.5, 10.0). Both pads have `/3V3` copper at 0.60 mm on the bottom (the soldered side) and `/GND` at 0.60 mm on the top.
- Step 9 lists V+, 5V, 3V3 and GND only. With PD_A bridged to 3V3, the meter sees D1 in series between V+ and 3V3: blocked one way, about 0.6 V the other way. No beep, so the check passes.
- Consequence, PD_A to 3V3: D1 is the only part between VIN and 3V3, with no resistor. At 15 V and no load, 3V3 rises towards 15 - 5.6 = 9.4 V. PD OK still lights. U3's 100 uF output capacitor is rated 6.3 V (Waveshare schematic, C5). Step 10 ("measure J1 before connecting anything") finds it before a load is attached, but only after U3 has been overstressed.
- Consequence, PD_A to GND: D1 sits directly across VIN and burns out; PD OK stays dark.
- Likelihood is low with the new 0.6 mm gap.
- Fix, step 9, add: "Also no beep from the R1 leg nearer D1 to 3V3 and to GND, and from the other R1 leg to 3V3."

**N2. Step 1: a correctly cut jumper does not read "open" in ohms, it reads about 14 kohm.** VERIFIED in Adafruit's board file; the resistance is calculated, not measured.
- Where: README Assembly step 1, "Check with a meter that the two cuts are open and the two bridges closed".
- "5V" (SJ1) is directly between VSET and GND. Once "15V" (SJ4) is bridged, R6 = 14 k lies parallel to the cut. The same holds for "1A" (SJ6) and "2A" (SJ7) with R8 = 14 k.
- Consequence: with a continuity beeper the text works. In ohms, a good board shows 14 k and can be taken for a bad cut, leading to needless extra cutting on U1.
- The reading is also a better test than the one described, because one measurement covers the cut and the bridge.
- Fix, step 1: "Measure across each cut, unpowered: about 14 kohm = cut and bridge both good; near 0 = not cut; much higher = the bridge ("15V" or "2A") is open."

## Round 2 changes, checked one by one (my area)
| Row | Result |
|---|---|
| 3 (0.6 mm, short check) | Gaps present: 0.60 mm on D1, R1, U3 pin 3, J1 pin 1, measured on pad shapes. Short check in place, incomplete: N1 |
| 4 (overload, D3) | Correct. MP9447 current limit 6 A min, 8 A typ (p. 4). 5.08 V x 6 A at an assumed 88 % = 2.31 A at 15 V, within a 3 A charger; 8 A needs 3.1 A |
| 5 (V+ measurement, meter check) | Correct. VSET open = 20 V, ISET 0 ohm = 1.25 A (HUSB238 tables 6, 7). Wording: N2. A charger without a 20 V, 2.25 A offer hides an open "15V" bridge in step 10; step 1 still finds it |
| 6 (bands under load) | Correct. Recalculated: no load 4.92 to 5.24 V and 3.22 to 3.42 V; at 15 V under load up to 5.30 and 3.47 V |
| 7 (both GND wires) | Correct. J1 pins 2 and 3 are both `/GND`, 6 A return at full load, 3 A per XH contact |
| 8 (4.3 to 4.9 V) | In place, same figure as the round 2 calculation; measurement still open in the README |
| 9 (12 V in the diagram) | Correct |
| 10 (`checks.py`) | U1 ground is taken at the header pin (13.2, 20.955). Rerun: VIN 17.0, 5V 15.1, 3V3 11.9, GND-IN 2.7, GND-OUT 9.8, GND-ALL 11.3 mV. README table agrees |
| 12 ("-" of LED1) | Now at x = 28.0, beside the cathode pad, which is on `/GND`: correct |
| 16 (R1 at 20 V) | Correct advice. My worst case is 0.30 W (21 V, zener -5 %, LED 1.8 V, R -5 %), README 0.28 W; both exceed 0.25 W. With 1 k: 0.20 W |

Side effects looked for: the larger J1 holes and the wider gaps change no net, and J1 pin order is the same on both patterns. The narrower areas stay below 1.7 A per mm width.

## Checked and found fine
- **Netlist:** fresh export equals `out/usb-c-pd.net` and `design.py`: 6 nets, 7 parts. No single-pin nets; only U1 SDA and SCL are open, on purpose. Pad nets on the board agree.
- **ERC / DRC on a scratch copy, zones refilled:** ERC 0; DRC 0, unconnected 0, parity 0. Zip content equals the `gerber/` files.
- **U1 pinout** against the Adafruit board file: V+ 7.62, GND 12.70, extra holes V+ 8.36 and GND 11.86. Correct, not mirrored.
- **U1 jumpers:** SJ4 "15V" = 14 k = 15 V. SJ7 "2A" = 14 k, nearest table step 13.7 k = 2.25 A. Factory state 5V and 1A closed (Adafruit guide). Selection rule as on p. 10; the charger table follows from it.
- **U2 / U3 pinout** against Waveshare's drawing and schematic: "+" and "-" correct at both ends. Common ground. The 0 ohm link position matches the wiki.
- **Input range:** wiki 6 to 36 V (5 V mode), 5 to 36 V (3.3 V mode). UVLO 4.3 V max rising. EN is pulled up by 499 k against 1 M internal: 3.3 V at 5 V in, threshold 1.4 V max.
- **Power:** both rails at 3 A = 24.9 W, about 1.9 A at 15 V, below the 2.25 A requested.
- **PD OK:** 2.1 mA at 9 V, 6.5 at 12 V, 10.9 at 15 V, 18.2 at 20 V. D1 cathode on VIN, LED1 cathode on GND. 1N5232B: 5.6 V at 20 mA, 5 uA at 3 V (Vishay 85588).
- **J1:** 5V, GND, GND, 3V3 on both patterns; both label columns on the back line up with their pads; matches family decision D1.
- **JST and JLCPCB figures in the README:** hole 0.9 +0.1 / 0, 3 A with AWG 22, 85 C; hole tolerance +0.13 / -0.08 mm. All as in the sources.
- **U1:** $5.95, in stock on the product page today.

## Could not be checked
- Waveshare shop page (no answer): SKU 29035 / 29036 and prices.
- Which HUSB238 variant Adafruit fits. The _003DD falls back to 5 V at 90 C instead of 150 C (p. 15).
- Charger negotiation, start-up under load, temperature, 5 V-only output: hardware needed, already listed in the README.
- Behaviour with a PD_A bridge (N1) is calculated, not simulated.

## Sources
HUSB238 Rev 2.6; MP9447 Rev 1.22; Waveshare schematic, drawing and wiki; Adafruit 5807 board file, product page and guide; JST XH datasheet; Vishay 85588; JLCPCB capabilities page.
