# mini-pcbs

Family of small hand-soldered boards to combine in electronics projects. First group: power supplies, one board per
input type, all with the same output connector. Project rules: `AGENTS.md`.

## Where things stand (2026-12-31)
| Board | Folder | Phase | Status |
|---|---|---|---|
| USB-C PD supply | `boards/usb-c-pd/` | 3-5 schematic, layout, fab package | done, review rounds 2 and 3 (five reviewers) without blockers, findings changed. Open before ordering: fit of a real Waveshare module |
| Barrel jack supply | - | - | not started |
| 24 V supply | - | - | not started |
| 5 V USB supply | - | - | not started |
| Li-ion (1 cell) supply | - | - | not started |
| Pico USB host carrier | `boards/pico-usb-host/` | 3-5 schematic, layout, fab package, printed stencil | rev B, review round 4 without blockers, ready to order |

Phases 1 and 2, phases 3 to 5 (released in one go: "yes, go, design it and build it", 2026-12-25) and review rounds 2 and 3 were each made on
their own branch, merged into `main` (fast-forward) on 2026-12-25 and 2026-12-26 at the user's request. The branches were deleted on 2026-12-27.

Published on 2026-12-27 as a public repository, github.com/sfilargi/mini-pcbs, at the user's request. Before that the history was rewritten once: names of
other projects replaced by neutral wording, commit hashes cited in the documents updated. Nothing else changed.

## Requirements
| # | Requirement | Basis |
|---|---|---|
| R1 | Small boards that can be combined in projects | user, 2026-12-25 |
| R2 | Only THT parts or modules / breakouts from hobby shops | user, 2026-12-25 |
| R3 | One board version per input: USB-C PD, barrel jack, Li-ion, 5 V USB, 24 V | user, 2026-12-25 |
| R4 | Outputs 5 V and 3.3 V where the input allows | user, 2026-12-25 |
| R5 | Current is configurable / set by the modules fitted | user, 2026-12-25 |
| R6 | Outputs on JST cables or screw terminals | user, 2026-12-25 |
| R7 | All soldering by hand | user, 2026-12-25 |

## Decisions for the whole family
| # | Date | Decision | Reason |
|---|---|---|---|
| D1 | 2026-12-25 | One 4-pin JST XH output: 1 = 5V, 2 = GND, 3 = GND, 4 = 3V3 | Both rails in one keyed plug. Two separate 2-pin plugs could be swapped and put 5 V on a 3.3 V circuit. A board without a rail leaves its pin open |
| D2 | 2026-12-25 | One place for the output connector: JST XH **or** a 4-way 5.08 mm screw terminal, same order. Fit one | R6; both side by side make the board larger |
| D5 | 2026-12-25 | One supply per rail; output cables wired 1:1 | The pinout is symmetrical, a crossed cable swaps 5 V and 3.3 V; a second source feeds back into the board |
| D3 | 2026-12-25 | Design limit 3 A per rail | JST XH: 3 A with AWG 22 (JST eXH datasheet). Waveshare recommends extra cooling above 3 A |
| D4 | 2026-12-25 | Common regulator: Waveshare DC5-36-TO-DC3V3-5, one per rail | 6-36 V in, one part for both voltages, dimensions and schematic published, $2.99-3.49. Pololu D24V22F5 / F3: 2.5 / 2.6 A, $26.95 each, "Rationed". DFRobot DFR1015: needs 7.5 V in. Adafruit 4739 / 4683 would give a 22 x 52 mm board but only 1.2 A and 21 V in: offered, user chose Waveshare (2026-12-25) |

## Input versions (preliminary, each gets its own phase 1)
| Board | 5V rail | 3V3 rail | Open point |
|---|---|---|---|
| USB-C PD | regulator | regulator | see its README |
| Barrel jack, 24 V | regulator | regulator | Fuse and reverse-polarity protection: the module's SMAJ36CA is a bidirectional TVS and does not block a reversed input |
| 5 V USB | straight from USB, not regulated | regulator (3.3 V mode accepts 5 V) | The module needs 5 V at least; USB can be lower |
| Li-ion, 1 cell | boost module | regulator fed by the boost module | Candidate Adafruit 4654: 5.2 V, 1 A, shared by both rails |

## Repo layout
| Path | Content |
|---|---|
| `AGENTS.md` (`CLAUDE.md` links to it) | project rules; section 5 differs from the other hardware repos |
| `boards/<name>/README.md` | design record of one board |
| `boards/<name>/hw/` | generated KiCad files, `tools/` = generators, `lib/` = module footprints, `out/` = results |
| `docs/reviews/<name>/` | reviewers' reports |
| `docker/` | KiCad 10 container, copied from an earlier project on 2026-12-25 |
