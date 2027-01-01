#!/bin/bash
# From an earlier project, library step added.
# Schematic -> netlist -> ERC. Run in container from hw/.
set -e
P=$(python3 -c "import sys; sys.path.insert(0,'tools'); import proj; print(proj.PROJ, proj.OUT)")
PROJ=${P% *}; OUT=${P#* }
python3 tools/modfp.py; python3 tools/prep_lib.py; python3 tools/mkpro.py
python3 tools/gen_sch.py
kicad-cli sch export netlist --format kicadsexpr -o $OUT/$PROJ.net $PROJ.kicad_sch >/dev/null
python3 tools/check_netlist.py $OUT/$PROJ.net
kicad-cli sch erc --severity-all --units mm -o $OUT/erc.rpt $PROJ.kicad_sch | tail -1
kicad-cli sch export pdf -o $OUT/$PROJ.pdf $PROJ.kicad_sch >/dev/null
grep -c -E "^\[" $OUT/erc.rpt || true
