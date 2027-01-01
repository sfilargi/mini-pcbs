# Pico USB host carrier rev B, review round 2: schematic / docs (2026-12-31)

## Verdict
Nothing in the schematic, circuit function or documents should stop the order. No MUST-FIX, no SHOULD-FIX, three NOTEs.

## MUST-FIX
None.

## SHOULD-FIX
None.

## NOTE
### N1. D1 stand-off voltage is below the top of the USB-C 5 V range
- Where: D1 SMAJ5.0A (C83329), net VIN, pad 1 at (18.6, 10.2).
- Numbers: Littelfuse SMAJ table: stand-off VR 5.0 V, leakage up to 800 uA at 5.0 V, breakdown 6.40-7.00 V at 10 mA, clamp 9.2 V at 43.5 A. A USB-C source may sit up to 5.5 V. Between 5.0 and 6.4 V the leakage is not specified.
- Status: diode figures VERIFIED (Littelfuse datasheet). The 5.5 V limit is from memory of the USB Type-C / PD specs, not read for this review: SUSPECTED.
- Consequence: possibly some mA of extra leakage with a charger at the top of its range. No damage expected: below breakdown.
- Fix (optional): SMAJ6.0A, same footprint, Littelfuse C223993 (13590 in stock 2026-12-31). Stand-off 6.0 V, breakdown 6.67-7.37 V, clamp 10.3 V at 38.8 A: still below the 12 V operating limit of U1 (SLVSA92C 7.3) and its 17 V absolute maximum (7.1). Change the "9.2 V" in README and `design.py` with it.

### N2. Assembly text: D1 direction is ambiguous, and no place to probe VIN is named
- Where: README "Assembly" steps 2 and 5.
- D1 lies horizontally: cathode pad 1 (VIN) at x = 18.6, anode pad 2 (GND) at x = 22.6, both y = 10.2. J3 is towards the board edge (contact row y = 6.58), so "bar towards J3" does not name one of the two possible directions. The bar faces R1. VERIFIED on the board file; the silkscreen and render are correct.
- Step 5 asks for "VIN to GND" but VIN is not printed on the board and the README names no pad for it.
- Consequence: a reversed D1 is a forward diode across the charger. A resistance reading may not show it.
- Fix: "D1 (bar towards R1)"; step 5: "VIN = the bar end of D1. In diode mode, red on VIN, black on GND: must not read 0.3 to 0.8 V".

### N3. Review round 1 is not recorded the way AGENTS.md asks
- Where: README "Where things stand"; `AGENTS.md` section 2 (section "Review rounds: finding -> change, and findings accepted without change + reason") and section 7 (reports in `docs/reviews/<board>/`).
- The frozen README has one sentence on round 1 and no "Review rounds" section. The frozen `docs/reviews/` holds only `usb-c-pd`. VERIFIED on the frozen copy.
- Consequence: documentation only. Round 1 findings on the parts that were kept (Pico, JP1, C7, second rows) cannot be traced.
- Fix: add the section with round 1 (findings on kept parts -> change; module findings: dropped with the modules) and round 2, and commit the reports.

## Checked and found fine
**Netlist.** Netlist exported again from the frozen schematic: 17 parts, 41 nets, identical to `design.py`, to `hw/out/pico-usb-host.net` and to the pad nets of the board. ERC re-run: 0. DRC re-run with schematic parity: 0 / 0 / 0.

**J3 (HRO drawing 2021-01-22, component-side layout).**
- Contact order B12 B9 A5 B5 A9 A12 with the opening down; `modfp.py` has the same order and the same 5.50 / 3.04 / 1.00 mm spacing.
- Placed at 180 deg: opening at y = 0, A5 / CC1 at x = 15.5 to R1, B5 / CC2 at 14.5 to R2, VBUS at 13.48 and 16.52, GND at 12.25 and 17.75.
- Separate 5.1 k on each CC. Rated 5 A, 20 V.

**U1 (SLVSA92C section 6, drawings 4210391-5/Q and 4210390-5/K).**
- Bottom view mirrored to top view gives counter-clockwise numbering; footprint agrees. At 180 deg pin 1 is at (11.0, 14.22) next to the dot and L1, pin 6 at (9.0, 17.47).
- Symbol pin numbers match the pin table, all 10 pins and the pad.
- EN to VIN, PS/SYNC to GND (power save on), FB to VOUT (required on the fixed version), pad to GND, VAUX 100 nF (0.1 uF recommended, 0.22 uF maximum). PG open drain to GND: no conflict in either state.
- Voltages: VIN 5 V nominal, clamp 9.2 V, limits 12 V / 17 V.

**Converter figures.**
- Output current with the lowest current limit (2.0 A), 80 % and 4.4 V in, equations 1 and 2: 0.80 x 2.0 x 0.88 = 1.41 A, above the 0.83 A (Pico) and 1.04 A (Pico W) of the budget.
- L1: 1 uH +/-20 %, inside +20 / -30 % of table 9-2. Saturation 4.1 A against 2.5 A average limit plus about 0.1 A half ripple.
- C1, C2 nominal 20 uF, as in TI's own circuit. C3-C5 66 uF is TI's typical value; no upper limit on output capacitance, so C7 is allowed (9.2.2.3.2). Start-up into a large capacitor is current-limited (8.3.2).
- README efficiency 90 / 93 / 90 % agrees with figure 9-5, 4.8 V curve. Loss at 1 A about 0.6 W.

**Power paths.**
- Host: U1 - JP1 - VBUS pin 40, as the "Important" note in Pico datasheet 4.5 requires. Output 5.03 to 5.25 V in power save.
- JP1 open: U1, C7 and C3-C5 are separated from VBUS; a computer on the micro-USB sees only the Pico. JP1 closed with a computer: known limit, in the README.
- C7 220 uF, 130 mohm (JLC API): meets the 120 uF low-ESR minimum of USB 2.0 7.2.4.1.
- D1 polarity: pin 1 = cathode = VIN in symbol, footprint and board. C7: square pad = 5V = "+".

**Pico and second rows.** All 40 pins against the Pico datasheet pinout. Pin 1 at (23.89, 75.63), pin 40 at (6.11, 75.63), micro-USB over the far edge. J1 pin n = Pico pin 20 + n, J2 pin n = Pico pin 21 - n. All 40 pin names on the back compared with the pad nets by script: 0 wrong. AGND left separate is allowed.

**README numbers checked against the source.** 95.6 mA (Pico table 2), 14.3 mA (Pico 2 table 2: 14260 uA), 271 mA (RM2 1.1), 300 mA (3V3 pin), power sums 4.1 / 5.2 W, 0.96 A input, 10 uF / 120 uF (USB 2.0), TPS63070 95 %, TPS55165-Q1 85 % and 0.8 A below 5.3 V, stocks and key figures of J3, U1, L1, D1, C1-C7, R1, R2 (JLC API 2026-12-31). `parts.csv` agrees with `design.py`.

## Could not be checked
- Effective capacitance of C1-C5 at 5 V bias: no bias curves read. TI allows -50 % on the output.
- Real temperature of U1: 48.7 C/W is TI's figure, not one for this 2-layer board. Already in "Cannot be closed without hardware".
- LTC3112 / LTC3115 row of the converter table, and prices of the rejected converters.
- No firmware and no `FIRMWARE.md` in the project: nothing to compare with the pin map.
