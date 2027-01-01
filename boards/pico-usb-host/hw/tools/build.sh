#!/bin/bash
# Everything, from hw/ on the host: ./tools/build.sh   (each step runs in the KiCad container)
K=../../../docker/kicad.sh; ok=0
$K bash tools/sch.sh && $K python3 tools/gen_pcb.py || exit 1
pids=(); for s in drc pics export; do $K bash tools/$s.sh & pids+=($!); done
$K python3 tools/checks.py & pids+=($!)
for p in "${pids[@]}"; do wait $p || ok=1; done
python3 - <<'E' || ok=1
import json, re, sys
d = json.load(open("out/drc.json")); n = sum(len(d[k]) for k in ("violations", "unconnected_items", "schematic_parity")); e = len(re.findall(r"^\[", open("out/erc.rpt").read(), re.M))
if n or e: print("DRC", n, "ERC", e); sys.exit(1)
E
[ $ok = 0 ] && echo "BUILD OK" || echo "BUILD FAILED"; exit $ok
