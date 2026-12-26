#!/bin/bash
# Everything, from hw/ on the host: ./tools/build.sh   (each step runs in the KiCad container)
K=../../../docker/kicad.sh; ok=0
$K bash tools/sch.sh && $K python3 tools/gen_pcb.py || exit 1
pids=(); $K bash tools/drc.sh & pids+=($!); $K bash tools/pics.sh & pids+=($!); $K bash tools/export.sh & pids+=($!)
for c in VIN 5V 3V3 GND-IN GND-OUT GND-ALL; do $K python3 tools/checks.py $c & pids+=($!); done
for p in "${pids[@]}"; do wait $p || ok=1; done
[ $ok = 0 ] && echo "BUILD OK" || echo "BUILD FAILED"; exit $ok
