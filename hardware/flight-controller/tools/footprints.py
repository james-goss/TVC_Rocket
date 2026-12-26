"""Footprints KiCad does not have (FC.pretty). Sizes from the makers' drawings, checked against LCSC's own footprints."""
import os, re, sys
K = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'


MODEL = '(model "${KIPRJMOD}/FC.3dshapes/%s.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))'


def fp(name, desc, attr, pads, body, marks=''):
    x1, y1, x2, y2 = body
    o = ['(footprint "%s" (version 20241229) (generator "fc-gen") (layer "F.Cu") (descr "%s") (attr %s)' % (name, desc, attr),
         '(property "Reference" "REF**" (at %g %g 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))' % ((x1 + x2) / 2, y1 - 1.2),
         '(property "Value" "%s" (at %g %g 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))' % (name, (x1 + x2) / 2, y2 + 1.2)]
    o.append('(fp_rect (start %g %g) (end %g %g) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))' % body)
    o.append('(fp_rect (start %g %g) (end %g %g) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))' % (x1 - .25, y1 - .25, x2 + .25, y2 + .25))
    o.append(marks)
    for n, kind, x, y, w, h, d in pads:
        if d: o.append('(pad "%s" thru_hole %s (at %g %g) (size %g %g) (drill %g) (layers "*.Cu" "*.Mask"))' % (n, kind, x, y, w, h, d))
        else: o.append('(pad "%s" smd %s (at %g %g) (size %g %g) (layers "F.Cu" "F.Mask" "F.Paste"))' % (n, kind, x, y, w, h))
    o.append(MODEL % name)
    return '\n'.join(x for x in o if x) + ')\n'


line = lambda a, b, c, d: '(fp_line (start %g %g) (end %g %g) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))' % (a, b, c, d)
frame = lambda x1, y1, x2, y2: line(x1, y1, x2, y1) + line(x2, y1, x2, y2) + line(x2, y2, x1, y2) + line(x1, y2, x1, y1)
dot = lambda x, y: '(fp_circle (center %g %g) (end %g %g) (stroke (width 0.2) (type solid)) (fill yes) (layer "F.SilkS"))' % (x, y, x + .1, y)
word = lambda s, x, y: '(fp_text user "%s" (at %g %g 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))' % (s, x, y)


def build(out):
    os.makedirs(out, exist_ok=True)
    w = lambda n, t: open(os.path.join(out, n + '.kicad_mod'), 'w').write(t)
    a, b = 0.7575, 0.5
    w('BMP384_LGA-10_2x2mm', fp('BMP384_LGA-10_2x2mm', 'Bosch BMP384, LGA-10, 2 x 2 mm, 0.5 mm pitch (datasheet 7.1)', 'smd',
      [(n, 'rect', x, y, .3, .3, 0) for n, x, y in ((1, -a, -.25), (2, -a, .25), (3, -b, a), (4, 0, a), (5, b, a), (6, a, .25), (7, a, -.25), (8, b, -a), (9, 0, -a), (10, -b, -a))],
      (-1, -1, 1, 1), dot(-1.35, -.9)))
    # lever hinge is at the COM end (pin 1)
    w('Omron_D2F-L3', fp('Omron_D2F-L3', 'Omron D2F-L3 snap switch, straight pins, 5.08 mm pitch: 1 COM (hinge end), 2 NO, 3 NC', 'through_hole',
      [(n, 'circle', x, 0, 2.2, 2.2, 1.2) for n, x in ((1, -5.08), (2, 0), (3, 5.08))], (-6.4, -2.9, 6.4, 2.9), frame(-6.5, -3, 6.5, 3) + word('PIN IN = SAFE', 0, 4)))
    w('KF350-3.5-2P', fp('KF350-3.5-2P', 'Screw terminal, 2 way, 3.5 mm pitch', 'through_hole',
      [(1, 'rect', -1.75, 0, 2, 2, 1.0), (2, 'circle', 1.75, 0, 2, 2, 1.0)], (-3.95, -3.5, 3.95, 3.4), frame(-4.05, -3.6, 4.05, 3.5)))
    w('MLT-5030', fp('MLT-5030', 'Magnetic buzzer 5 x 5 x 3 mm: 1 not connected, 2 plus, 3 minus', 'smd',
      [(1, 'rect', 1.75, -2.288, 1.12, 2.42, 0), (2, 'rect', -1.75, -2.288, 1.12, 2.42, 0), (3, 'rect', -1.75, 2.288, 1.12, 2.42, 0)], (-2.6, -2.6, 2.6, 2.6),
      line(-2.7, -1, -2.7, 1) + line(2.7, -1, 2.7, 2.7) + line(2.7, 2.7, -1, 2.7) + word('+', -3.2, -2.6)))
    # u-blox kept the SAM-M8Q pads for the SAM-M10Q
    t = open(K + 'RF_GPS.pretty/ublox_SAM-M8Q.kicad_mod').read().replace('"ublox_SAM-M8Q"', '"ublox_SAM-M10Q"')
    i = t.find('(model '); w('ublox_SAM-M10Q', (t[:t.rstrip().rfind(')')] if i < 0 else t[:i]).rstrip() + '\n\t' + MODEL % 'ublox_SAM-M10Q' + '\n)\n')


if __name__ == '__main__':
    build(sys.argv[1])
