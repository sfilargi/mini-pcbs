# Schematic / circuit function review, round 2: usb-c-pd rev A, commit bb4fe6b

## Verdict
**Nothing in the schematic or circuit function stops the order.** No MUST-FIX. One SHOULD-FIX and five NOTEs, all README text; no netlist, footprint or gerber change.

JLCPCB assembly does not apply: `AGENTS.md` section 5 and README phase 5 say bare board, hand-soldered. No LCSC BOM, CPL or Basic/Extended check was done; the actual parts were checked against makers' data instead. No MCU, firmware, crystal or op-amp in the design.

## Findings

### SHOULD-FIX

**S1. The outputs are not limited to 3 A, and the stated reason for having no fuse does not cover them.** VERIFIED from datasheets, consequence calculated.
- Where: board README Decisions D3 ("No fuse on this board: Charger limits the current") and "Limits in use"; nets `/5V`, `/3V3`; J1.
- Numbers: MP9447 current limit 6 A min, 8 A typ (datasheet Rev 1.22, p. 4). JST XH and AWG 22: 3 A (JST XH datasheet). 5.1 V x 6 A at an assumed 88 % needs 2.3 A at 15 V; 8 A needs 3.1 A. The first is within a 45 W (15 V, 3 A) charger's rating, the second about at its limit.
- Consequence: a partial short or overload of 3 to 6 A on one rail is limited by neither the charger nor the module. Contact and wire run at up to about twice their rating, and four times the heating. A dead short is covered: the module goes into hiccup.
- Fix: README. Add to "Limits in use": "**Overload:** each rail can deliver 6 to 8 A before the module limits. J1 with JST and AWG 22 is good for 3 A. Fuse the load cable at 3 A if the load can fail that way." Change the D3 reason to "Charger limits the input current; the outputs are limited only by the modules, 6 to 8 A".

### NOTE

**N1. PD OK does not prove 15 V; step 9 misses two jumper errors.** VERIFIED (HUSB238 Rev 2.6, tables 6 and 7; U1 board file).
- "5V" cut but the "15V" bridge not made: VSET open = 20 V requested. PD OK lights and J1 reads correctly. All parts stay within rating (modules 36 V, R1 0.23 W of 0.25 W), but the "Accepted single fault" would then put 20 V on a rail, not "up to 15 V".
- "1A" not cut: ISET stays 0 ohm = 1.25 A requested, whatever is on "2A". Not visible without a load.
- Fix: step 9, add "measure V+ to GND at U1's extra holes: about 15 V with a charger that offers 15 V at 2.25 A or more; about 20 V = the 15V bridge is open". Step 1, add "check with a meter that the cut jumpers are open".

**N2. The step 3 pass bands hold without load only.** VERIFIED by calculation.
- No load: 5.08 V (4.92 to 5.24) and 3.32 V (3.22 to 3.42). This reproduces the README values.
- Under load at 15 V the module's ramp network (R5 845 k, C8 390 pF) adds 20 mV / 23 mV ripple at FB, half of which shifts the output: 5.14 V typical, 5.30 V worst case; 3.37 V typical, 3.47 V worst case. Load regulation not included.
- Consequence: a good module can read above 5.24 V under load and look faulty.
- Fix: step 3, add "(without load; under load up to 5.30 and 3.47 V is normal)".

**N3. Both GND wires are needed above 3 A total.** VERIFIED (netlist: J1 pins 2 and 3 both `/GND`; 6 A return at full load, 3 A per XH contact).
- Consequence: a cable with one GND wire carries up to 6 A on a 3 A contact.
- Fix: "Limits in use", Cable: "connect both GND wires".

**N4. The 5V rail with a 5 V charger can be lower than "about 4.5 to 4.9 V".** Calculated, not measured (the README already lists the measurement as open).
- Minimum off-time 100 ns gives 95 % maximum duty. With 5.0 V at the module: 4.75 V without load, about 4.5 V at 3 A. With 4.75 V: 4.53 V without load, about 4.3 V at 3 A. Inductor resistance assumed 25 mohm.
- Fix: write "about 4.3 to 4.9 V, depending on load and charger".

**N5. The block diagram omits 12 V.** VERIFIED. It says "VIN (5 / 9 / 15 V)"; the charger table has a 12 V row. Fix: "5 / 9 / 12 / 15 V".

## Round 1 fixes, checked one by one (my area)
| Fix | Result |
|---|---|
| Second label column for JST | Correct. Labels at y 14.43 / 11.93 / 9.43 / 6.93 match the JST pads 5V / GND / GND / 3V3; TB column at 18.3 / 13.22 / 8.14 / 3.06 matches the terminal pads |
| First test at 6.0 V, 0.2 A | Correct and useful. Open link: FB is pulled down by R8 with only R5 (845 k) from SW, so the output goes to maximum duty, about 5.7 V at 6.0 V in. That is outside both bands and below the 6.3 V rating of the 100 uF output capacitor. U3 with the link still at 5 V reads about 5.1 V: also caught |
| Pass bands | Correct without load, see N2 |
| Accepted fault text | Mechanism correct; voltage see N1 |
| "Limits in use": start-up | Correct. HUSB238 GATE turns on after POR by default (p. 9), so 5 V passes first. 5 V x 3 A x 0.9 = 13.5 W |
| "Limits in use": back-feed | Correct. Path: high-side body diode in the MP9447, then the body diode of Q1 on U1 (drain on VOUT, source on VBUS) |
| Charger table, 12 V row | Correct: 24.3 W and 13.5 W |
| U2 / U3 polarity on the back, "K", "-" | Correct against the pad nets |
| LED red or yellow, parts.csv | Correct. SXH-001T-P0.6 takes AWG 28 to 22; 24 header pins adds up |
| GND-ALL and JST cases in `checks.py` | Rerun, all OK. Highest drop 15.4 mV (VIN) |

## Checked and found fine
- **Netlist:** fresh export from the schematic equals `out/usb-c-pd.net` and `design.py`: 6 nets, 7 parts. No single-pin nets; only U1 SDA and SCL are open, on purpose. Pad nets read from the board agree.
- **ERC / DRC rerun on a scratch copy:** ERC 0; DRC 0, unconnected 0, parity 0, with zones refilled.
- **U1 pinout against Adafruit's board file:** SDA 2.54, SCL 5.08, V+ 7.62, GND 12.70; terminal holes V+ 8.36, GND 11.86 (part is mirrored on the back, taken into account). Not mirrored on our board.
- **U1 jumpers:** "15V" = 14 k = 15 V. "1A" = 0 ohm = 1.25 A. "2A" = 14 k: 1.33 to 1.47 V at ISET, nearest table step 2.25 A. "3A" = open = 3.25 A. The advice not to use "3A" is right. PDO selection matches p. 10. Adafruit's guide confirms 5V and 1A closed as delivered.
- **SDA / SCL open:** no pull-ups on U1. The HUSB238 stand-alone circuit (figure 4) leaves them open too. No ESD or level issue in this use.
- **U2 / U3 pinout against drawing and schematic:** + and - sides correct at both ends, not mirrored. Input and output share one ground.
- **Regulator input range:** UVLO rising 4.3 V max. EN via 499 k with internal 1 M pull-down: on at 2.1 V at most. 3.3 V from 5 V needs about 67 % duty, limit 95 %. 6 V for the 5 V mode is right. 20 V is well below 36 V.
- **Power:** 24.9 W out for both rails at 3 A = 27.7 W in = 1.84 A at 15 V, below 2.25 A. 90 % is conservative for 3.3 V (MP9447 curve: about 95 % at 12 V in, 1 to 3 A).
- **5 V to 15 V step with U2 in dropout:** estimate below 0.1 V overshoot at the PD slew limit of 30 mV/us. Not simulated.
- **Input capacitance:** 14 uF on U1 + 2 x 11 uF = 36 uF nominal behind Q1. Below the 100 uF allowed for a PD sink after negotiation; above the 10 uF at attach, as U1 alone already is.
- **PD OK:** 2.1 mA at 9 V, 6.5 at 12 V, 10.9 at 15 V, 18.2 at 20 V. R1 0.23 W and D1 0.10 W at 20 V. D1 is in reverse (cathode on VIN), LED1 cathode on GND: correct. At 5.5 V only leakage flows.
- **J1:** same order on both hole patterns, matches family decision D1.
- **README statements** on parts, settings, jumpers and Waveshare ranges agree with the makers' pages, apart from the findings above.

## Could not be checked
- Waveshare shop page (timed out twice): SKU 29035 / 29036 and prices.
- Which HUSB238 variant Adafruit fits. The _003DD falls back to 5 V at 90 C chip temperature instead of 150 C (ordering guide, p. 15). U1 sits beside the regulators; if VIN drops to 5 V when hot, this is a candidate.
- Real behaviour: charger negotiation, start-up under load, temperature, 5 V-only output. Already in "Cannot be closed without hardware".
- The USB PD figures (slew rate, sink capacitance) are from memory, not read from the specification. They do not support any finding.

## Sources
HUSB238 Rev 2.6; MP9447 Rev 1.22 (10/24/2018, via JLC C65839); Waveshare schematic, drawing and wiki; Adafruit 5807 board file, product page and guide; JST XH datasheet; Vishay 85588. Scratch evidence: `erc.rpt`, `drc.rpt`, `fresh.net` beside this file.
