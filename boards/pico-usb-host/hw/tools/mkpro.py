"""Write the .kicad_pro: board rules. JLCPCB 2-layer 1 oz limits read 2026-12-25 (jlcpcb.com/capabilities/pcb-capabilities): PTH to track 0.28 (0.35 recommended),
pad hole to hole 0.45, routed edge 0.2, legend 1.0 / 0.15, PTH ring 0.18 (0.25 recommended). Ours are equal (hole to hole, legend) or wider.
Clearance 0.2 and connection 0.25 only because of the 0.5 mm pitch of U1; the current paths are checked by checks.py."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import proj
c = lambda n, clr, w, prio: {"name": n, "clearance": clr, "track_width": w, "via_diameter": 0.8, "via_drill": 0.4, "diff_pair_width": 0.2, "diff_pair_gap": 0.25,
    "diff_pair_via_gap": 0.25, "microvia_diameter": 0.3, "microvia_drill": 0.1, "bus_width": 12, "wire_width": 6, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)",
    "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": prio, "tuning_profile": ""}
pro = {"meta": {"filename": proj.PROJ + ".kicad_pro", "version": 3},
  "net_settings": {"classes": [c("Default", 0.2, 0.4, 2147483647)], "meta": {"version": 5}, "net_colors": None, "netclass_assignments": None, "netclass_patterns": []},
  "board": {"design_settings": {"rules": {"max_error": 0.005, "min_clearance": 0.2, "min_connection": 0.25, "min_copper_edge_clearance": 0.4, "min_hole_clearance": 0.35,
    "min_hole_to_hole": 0.45, "min_resolved_spokes": 2, "min_silk_clearance": 0.0, "min_text_height": 1.0, "min_text_thickness": 0.15, "min_through_hole_diameter": 0.3,
    "min_track_width": 0.25, "min_via_annular_width": 0.15, "min_via_diameter": 0.6}, "rule_severities": {"silk_overlap": "ignore", "silk_over_copper": "ignore"}}}}
json.dump(pro, open(proj.PROJ + ".kicad_pro", "w"), indent=2)
