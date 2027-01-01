"""Own footprints from the makers' drawings (README "Phase 2"). Writes lib/minipcb.pretty."""
import os
OUT = os.path.join(os.path.dirname(__file__), '..', 'lib', 'minipcb.pretty')
def rect(x0, y0, x1, y1, layer, w, fill="no"):
    return f'\t(fp_rect (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) (stroke (width {w}) (type solid)) (fill {fill}) (layer "{layer}"))\n'
def line(x0, y0, x1, y1, layer='F.SilkS', w=0.15):
    return f'\t(fp_line (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) (stroke (width {w}) (type solid)) (layer "{layer}"))\n'
def dot(x, y, r=0.15): return f'\t(fp_circle (center {x:.3f} {y:.3f}) (end {x+r:.3f} {y:.3f}) (stroke (width 0.15) (type solid)) (fill yes) (layer "F.SilkS"))\n'
def text(t, x, y, layer='F.Fab', s=1.0):
    return f'\t(fp_text user "{t}" (at {x:.3f} {y:.3f}) (layer "{layer}") (effects (font (size {s} {s}) (thickness {s*0.15:.3f}))))\n'
def pad(n, x, y, drill, size, first=False):
    return f'\t(pad "{n}" thru_hole {"rect" if first else "circle"} (at {x:.3f} {y:.3f}) (size {size} {size}) (drill {drill}) (layers "*.Cu" "*.Mask"))\n'
def smd(n, x, y, w, h, paste=True, mask=None):
    return (f'\t(pad "{n}" smd rect (at {x:.3f} {y:.3f}) (size {w} {h}) (layers "F.Cu"{" \"F.Paste\"" if paste else ""} "F.Mask")'
            + (f' (solder_mask_margin {mask})' if mask is not None else '') + ')\n')
def paste(x, y, w, h): return f'\t(pad "" smd rect (at {x:.3f} {y:.3f}) (size {w} {h}) (layers "F.Paste"))\n'
def slot(n, x, y): return f'\t(pad "{n}" thru_hole oval (at {x:.3f} {y:.3f}) (size 1.1 1.8) (drill oval 0.6 1.2) (layers "*.Cu" "*.Mask"))\n'
def npth(x, y, d): return f'\t(pad "" np_thru_hole circle (at {x:.3f} {y:.3f}) (size {d} {d}) (drill {d}) (layers "*.Cu" "*.Mask"))\n'
def write(name, box, body, descr, attr='smd', court=None):
    x0, y0, x1, y1 = box; cx, cy = (x0+x1)/2, (y0+y1)/2; c = court or (x0-0.1, y0-0.1, x1+0.1, y1+0.1)
    s = (f'(footprint "{name}" (version 20240108) (generator "modfp") (layer "F.Cu")\n\t(descr "{descr}")\n'
         f'\t(property "Reference" "REF**" (at {cx:.3f} {cy-1.5:.3f}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n'
         f'\t(property "Value" "{name}" (at {cx:.3f} {cy+1.5:.3f}) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))\n\t(attr {attr})\n')
    s += rect(*box, 'F.Fab', 0.1) + rect(*c, 'F.CrtYd', 0.05) + body + ')\n'
    os.makedirs(OUT, exist_ok=True); open(os.path.join(OUT, name + '.kicad_mod'), 'w').write(s)

# USB-C socket HRO TYPE-C-31-M-17, maker's drawing 2021-01-22 "RECOMMEND P.C.B LAYOUT". Origin: middle of the rear pegs; opening towards +y, board edge at y = 6.4.
# Slots 0.6 x 1.2 instead of 0.5 x 1.2, ring 1.1 x 1.8 instead of 1.0 x 1.7 (0.5 is the limit of the board house).
b = ''
for n, x, w in (('B12', -2.75, .9), ('B9', -1.52, .8), ('A5', -.5, .7), ('B5', .5, .7), ('A9', 1.52, .8), ('A12', 2.75, .9)): b += smd(n, x, -0.18, w, 1.6)
for x in (-4.32, 4.32):
    for y in (0, 3.8): b += slot('SH', x, y) + paste(x, y, 1.1, 1.8)
    b += line(x*1.055, 1.2, x*1.055, 2.6)
b += line(-4.55, 5.0, -4.55, 6.2) + line(4.55, 5.0, 4.55, 6.2)
write('USB-C_HRO_TYPE-C-31-M-17', (-4.47, -0.4, 4.47, 6.4), b, 'HRO TYPE-C-31-M-17, 6 contacts, from the maker drawing', court=(-4.97, -1.1, 4.97, 6.4))

# TI DSC (S-PWSON-N10), land pattern 4210390-5/K and stencil 4210390-5/K note E. Pin 1 bottom left. Pins 0.3 mm longer outwards (iron), mask margin 0.05; centre pad and fingers 0, or the strips get thinner than JLCPCB's 0.10.
# Centre pad = PGND with four fingers per side: reachable with an iron. Paste: four windows 0.90 x 0.65, pins 0.23 wide, none on the fingers.
b = ''
for i in range(10):
    x, y = (-1 + .5*i, 1.625) if i < 5 else (1 - .5*(i-5), -1.625)
    b += smd(i+1, x, y, .28, 1.15, False, 0.05) + paste(x, y - (.1 if y > 0 else -.1), .23, .85)
b += smd(11, 0, 0, 2.15, 1.7, False, 0)
for s in (-1, 1):
    for y in (-.6, -.2, .2, .6): b += smd(11, s*1.375, y, .8, .25, False, 0)
    for y in (-.435, .435): b += paste(s*.56, y, .9, .65)
b += dot(-1.65, 2.3)
write('TI_DSC_WSON-10', (-1.5, -1.5, 1.5, 1.5), b, 'TI DSC S-PWSON-N10 3x3 mm 0.5 mm pitch, land pattern 4210390-5/K', court=(-2.0, -2.35, 2.0, 2.35))

# cjiang FNR5020S, datasheet page 2: a 2.3, b 1.4, c 4.2. Pads left and right.
b = smd(1, -1.85, 0, 1.4, 4.2) + smd(2, 1.85, 0, 1.4, 4.2) + line(-2.5, -2.65, 2.5, -2.65) + line(-2.5, 2.65, 2.5, 2.65)
write('L_cjiang_FNR5020S', (-2.5, -2.5, 2.5, 2.5), b, 'cjiang FNR5020S 5x5x2 mm, land pattern from the datasheet', court=(-2.75, -2.75, 2.75, 2.75))

# Raspberry Pi Pico, datasheet figures 2 to 4. Micro-USB at the top, pin 1 top left.
b = ''
for i in range(20): b += pad(i+1, 1.61, 1.37 + 2.54*i, 1.0, 1.7, i == 0) + pad(40-i, 19.39, 1.37 + 2.54*i, 1.0, 1.7)
b += npth(4.8, 2.0, 2.2) + npth(16.2, 49.0, 2.2)
b += rect(6.5, -1.3, 14.5, 4.5, 'Dwgs.User', 0.1) + text('USB', 10.5, 2) + text('1', 3.3, 1.4) + text('40', 17.4, 3.9)
write('RaspberryPi_Pico_THT', (0, 0, 21, 51), b, 'Raspberry Pi Pico on pin headers, from the Pico datasheet figures 2-4; two of its four screw holes, diagonal: the one beside pin 40 would pinch VBUS', 'through_hole')
# Stencil opening on a screw hole: paste layer only, no copper, no mask, no courtyard
open("lib/minipcb.pretty/Stencil_Hole_2.2mm.kicad_mod", "w").write('''(footprint "Stencil_Hole_2.2mm" (version 20240108) (generator "modfp") (layer "F.Cu")
	(descr "Opening in the paste stencil on a 2.2 mm screw hole, for alignment. Paste layer only")
	(attr board_only exclude_from_pos_files exclude_from_bom allow_missing_courtyard)
	(pad "" smd circle (at 0 0) (size 2.2 2.2) (layers "F.Paste"))
)
''')
