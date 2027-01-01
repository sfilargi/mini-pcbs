#!/bin/bash
# run in container from hw/
P=$(python3 -c "import sys; sys.path.insert(0,'tools'); import proj; print(proj.PROJ, proj.OUT)")
PROJ=${P% *}; export OUT=${P#* }
kicad-cli pcb drc --schematic-parity --severity-all --format json --units mm -o $OUT/drc.json $PROJ.kicad_pcb >/dev/null &
kicad-cli pcb drc --schematic-parity --severity-all --units mm -o $OUT/drc.rpt $PROJ.kicad_pcb >/dev/null
wait
python3 - <<'P'
import json, collections, os
d = json.load(open(os.environ['OUT'] + '/drc.json'))
for key in ('violations', 'unconnected_items', 'schematic_parity'):
    c = collections.Counter((v['severity'], v['type']) for v in d.get(key, []))
    print(key, len(d.get(key, [])))
    for (sev, t), n in sorted(c.items()):
        print(f"   {sev:8s} {t:32s} {n}")
P
