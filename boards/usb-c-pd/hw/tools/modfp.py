"""Module footprints from the makers' data (README "Dimensions for the footprints"). Writes lib/minipcb.pretty."""
import os
OUT = os.path.join(os.path.dirname(__file__), '..', 'lib', 'minipcb.pretty')

def rect(x0, y0, x1, y1, layer, w):
    return (f'\t(fp_rect (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) '
            f'(stroke (width {w}) (type solid)) (fill no) (layer "{layer}"))\n')

def text(t, x, y, layer='F.Fab', s=1.0):
    return (f'\t(fp_text user "{t}" (at {x:.3f} {y:.3f}) (layer "{layer}") '
            f'(effects (font (size {s} {s}) (thickness {s*0.15:.3f}))))\n')

def pad(n, x, y, drill, size, first=False):
    return (f'\t(pad "{n}" thru_hole {"rect" if first else "circle"} (at {x:.3f} {y:.3f}) '
            f'(size {size} {size}) (drill {drill}) (layers "*.Cu" "*.Mask"))\n')

def npth(x, y, d):
    return f'\t(pad "" np_thru_hole circle (at {x:.3f} {y:.3f}) (size {d} {d}) (drill {d}) (layers "*.Cu" "*.Mask"))\n'

def write(name, w, h, body, descr):
    s = (f'(footprint "{name}" (version 20240108) (generator "modfp") (layer "F.Cu")\n\t(descr "{descr}")\n'
         f'\t(property "Reference" "REF**" (at {w/2:.3f} {h/2-1.5:.3f}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n'
         f'\t(property "Value" "{name}" (at {w/2:.3f} {h/2+1.5:.3f}) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
         '\t(attr through_hole)\n')
    s += rect(0, 0, w, h, 'F.Fab', 0.1) + rect(-0.1, -0.1, w+0.1, h+0.1, 'F.CrtYd', 0.05) + body + ')\n'
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name + '.kicad_mod'), 'w').write(s)

# Adafruit 5807. Origin = corner beside the USB connector, y towards the header. Board file has y up from the header end.
H = 23.495
Y = lambda y: H - y
b = ''          # D- and D+ get no hole: not used, and VIN passes there
for i, (n, x) in enumerate((('SDA', 2.54), ('SCL', 5.08), ('V+', 7.62), ('GND', 12.70))):
    b += pad(i+1, x, Y(2.54), 1.0, 1.7, i == 0) + text(n, x, Y(0.6), s=0.7)
b += pad(3, 8.36, Y(4.572), 1.0, 1.7) + pad(4, 11.86, Y(4.572), 1.0, 1.7)   # terminal holes, optional wire links
b += npth(2.413, Y(20.955), 2.7) + npth(17.653, Y(20.955), 2.7)
b += rect(10.16-4.5, -1.0, 10.16+4.5, 6.5, 'F.Fab', 0.1) + text('USB-C', 10.16, 3)
write('Adafruit_5807_HUSB238', 20.32, H, b, 'Adafruit 5807, from the Eagle board file; 1-4 = SDA SCL V+ GND, D- and D+ left out')

# Waveshare DC5-36-TO-DC3V3-5, output end at the top (y = 0), + side left. Holes centred on the 16 mm width.
b = ''
for i in range(6):
    b += pad(3 if i < 3 else 4, 8 + (i-2.5)*2.54, 1.6, 1.0, 1.8, i == 0)
for i in range(4):
    b += pad(1 if i < 2 else 2, 8 + (i-1.5)*3.5, 1.6+27.8, 1.0, 2.2, i == 0)
b += text('+ OUT -', 8, 3.8) + text('+ IN -', 8, 27.2)
write('Waveshare_DC5-36-TO-DC3V3-5', 16, 33, b, 'Waveshare DC5-36-TO-DC3V3-5, from the dimension drawing; 1 VIN+ 2 VIN- 3 VOUT 4 GND')
