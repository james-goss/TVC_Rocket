"""3D shapes for the nine parts KiCad has none of (FC.3dshapes). Simple shapes with the makers' outside sizes.

    python3 models.py FOLDER        writes one small CAD project per part, which the 3D Builds tool exports as STEP

Axes are KiCad's: the footprint's own origin, x right, y up (footprint y is down), z up from the board's surface. Millimetres.
"""
import json, os, sys, math
MAT = {'black': ('#1d1d1f', 'ABS'), 'steel': ('#c9ccd1', '304 stainless'), 'gold': ('#d6b04c', '360 brass'), 'yellow': ('#e8b51e', 'ABS'), 'green': ('#2f8f4e', 'ABS'),
       'ceramic': ('#d9cdb4', 'ABS'), 'pcb': ('#1c5a3a', 'ABS'), 'silver': ('#dfe2e6', '304 stainless'), 'white': ('#eceae4', 'ABS')}
n = lambda v: f'{v:.4f}'.rstrip('0').rstrip('.') + ' mm' if abs(v) > 1e-9 else '0'
pt = lambda p: '[' + ', '.join(n(c) for c in p) + ']'


class Shape:
    def __init__(s): s.L = []; s.k = 0
    def _n(s, b): s.k += 1; return f'{b}_{s.k}'
    def box(s, x1, y1, z1, x2, y2, z2, r=0, cut=False):
        a, b = s._n('plan'), s._n('cutout' if cut else 'block'); c = f', corner: {n(r)}' if r else ''
        s.L.append(f'  sketch {a} on xy({n(z2 if cut else z1)}) {{ outline = rect({n(x2 - x1)}, {n(y2 - y1)}, center: [{n((x1 + x2) / 2)}, {n((y1 + y2) / 2)}]{c}) }}')
        s.L.append(f'  {b} = cut({a}, depth: {n(z2 - z1)})' if cut else f'  {b} = extrude({a}, {n(z2 - z1)})'); return s
    def cyl(s, x, y, z1, z2, d, cut=False):
        a, b = s._n('plan'), s._n('cutout' if cut else 'post')
        s.L.append(f'  sketch {a} on xy({n(z2 if cut else z1)}) {{ outline = circle(d: {n(d)}, center: [{n(x)}, {n(y)}]) }}')
        s.L.append(f'  {b} = cut({a}, depth: {n(z2 - z1)})' if cut else f'  {b} = extrude({a}, {n(z2 - z1)})'); return s
    def side(s, pts, y1, y2, cut=False):
        """outline in x, z, pushed from y1 to y2"""
        a, b = s._n('view'), s._n('cutout' if cut else 'slab')
        s.L.append(f'  frame {a}_f = place(origin: [0, {n(y2 if cut else y1)}, 0], z: [0, 1, 0], x: [1, 0, 0])')   # its y is -z
        s.L.append(f'  sketch {a} on {a}_f {{ outline = polygon([{", ".join(pt((x, -z)) for x, z in pts)}]) }}')
        s.L.append(f'  {b} = cut({a}, depth: {n(y2 - y1)})' if cut else f'  {b} = extrude({a}, {n(y2 - y1)})'); return s
    def pin(s, pts, d): s.L.append(f'  {s._n("pin")} = tube(along: [{", ".join(pt(p) for p in pts)}], d: {n(d)}, bend: {n(d * .8)})'); return s
    def text(s, colour, name):
        c, m = MAT[colour]
        return f'partdown 3\npart "{name}" {{\n  material "{m}"\n  color "{c}"\n' + '\n'.join(s.L) + '\n}\n'


def stadium(w, h, z, k=10):
    """rounded slot outline in x, z"""
    r = h / 2; a = w / 2 - r; o = []
    for c, t0 in ((a, -90), (-a, 90)):
        o += [(c + r * math.cos(math.radians(t0 + 180 * i / k)), z + r + r * math.sin(math.radians(t0 + 180 * i / k))) for i in range(k + 1)]
    return o


def models():
    S = Shape; M = {}
    # TI TPS2121, 2 x 2.5 mm, 1 mm tall at most
    p = S(); [p.box(x - w / 2, y - h / 2, 0, x + w / 2, y + h / 2, .2) for x, y, w, h in
             [(sx * .56, sy * .35, .9, .24) for sx in (-1, 1) for sy in (-1, 1)] + [(x, sy * 1.02, .24, .48) for x in (-.75, -.25, .25, .75) for sy in (-1, 1)]]
    M['Texas_VQFN-HR-12_2x2.5mm_P0.5mm'] = {'black': S().box(-1, -1.25, .01, 1, 1.25, .95).cyl(-.7, .9, .9, 1.05, .3, cut=True), 'silver': p}
    # Bosch BMP384: a metal lid with one air hole on a small base
    M['BMP384_LGA-10_2x2mm'] = {'pcb': S().box(-1, -1, 0, 1, 1, .2), 'steel': S().box(-.93, -.93, .2, .93, .93, .75, r=.15).cyl(.45, .45, .4, .85, .35, cut=True)}
    # Omron D2F-L3 from its drawing, lever drawn part way down as the arming pin holds it. The hinge is at the COM end
    b = S().box(-6.4, -2.9, 0, 6.4, 2.9, 6.5)
    lev = S().side([(-5.6, 6.5), (-5.6, 6.9), (1.2, 8.1), (1.55, 9.2), (2.1, 9.65), (2.9, 9.7), (3.5, 9.3), (3.75, 8.7), (3.45, 8.7), (3.2, 9.1), (2.8, 9.4), (2.2, 9.35), (1.85, 9.05), (1.5, 7.8), (-5.3, 6.5)], -1.5, 1.5)
    pins = S(); [pins.box(x - .45, -.2, -3.5, x + .45, .2, .3) for x in (-5.08, 0, 5.08)]
    M['Omron_D2F-L3'] = {'black': b, 'steel': lev, 'silver': pins}
    # USB-C socket, 16 pin. It opens towards the footprint's +y, which is -y here
    sh = S().side(stadium(8.94, 3.2, 0), -3.65, 3.65).side(stadium(8.34, 2.6, .3), -3.75, 2.6, cut=True)
    for x in (-4.32, 4.32): sh.box(x - .15, 3.13 - .75, -1, x + .15, 3.13 + .75, 1.4).box(x - .15, -1.05 - .5, -1, x + .15, -1.05 + .5, 1.4)
    c = S(); [c.box(x - w / 2, 3.4, 0, x + w / 2, 4.6, .15) for x, w in [(sx * v, .5) for sx in (-1, 1) for v in (3.25, 2.45)] + [(v, .22) for v in (-1.75, -1.25, -.75, -.25, .25, .75, 1.25, 1.75)]]
    M['USB_C_Receptacle_HRO_TYPE-C-31-M-12'] = {'steel': sh, 'black': S().box(-3.3, -2.9, 1.25, 3.3, 2.7, 1.95).box(-4, 2.62, .35, 4, 3.6, 2.85), 'gold': c}
    # u-blox SAM-M10Q: board, metal can, ceramic antenna, silver patch
    M['ublox_SAM-M10Q'] = {'pcb': S().box(-7.75, -7.75, 0, 7.75, 7.75, .8), 'steel': S().box(-7, -7, .8, 7, 7, 2.2, r=.5), 'ceramic': S().box(-7.5, -7.5, 2.2, 7.5, 7.5, 6.2, r=.4),
                           'silver': S().box(-5.6, -5.6, 6.2, 5.6, 5.6, 6.26).cyl(0, 1.6, 6.2, 6.3, 1.6)}
    # XKB TS-1187A push button
    l = S(); [l.box(min(x * 2.4, x * 3.2), y - .35, 0, max(x * 2.4, x * 3.2), y + .35, .15) for x in (-1, 1) for y in (-1.875, 1.875)]
    M['SW_Push_1P1T_XKB_TS-1187A'] = {'black': S().box(-2.5, -2.5, 0, 2.5, 2.5, .7, r=.4).cyl(0, 0, 1.05, 1.5, 2), 'steel': S().box(-2.55, -2.55, .7, 2.55, 2.55, 1.1, r=.4), 'silver': l}
    # 5 x 5 x 3 mm buzzer, sound hole on top
    q = S(); [q.box(x - .5, y - .4, 0, x + .5, y + .4, .2) for x, y in ((1.75, 2.35), (-1.75, 2.35), (-1.75, -2.35))]
    M['MLT-5030'] = {'black': S().box(-2.5, -2.5, .05, 2.5, 2.5, 3, r=.3).cyl(0, 0, 2.2, 3.1, 1.2, cut=True), 'silver': q}
    # KF350 screw terminal. Wires go in on the footprint's -y side, +y here, which the board's lettering points at
    g = S().box(-3.95, -3.4, 0, 3.95, 3.5, 8.5); sc = S(); tp = S()
    for x in (-1.75, 1.75):
        g.cyl(x, .3, 6.5, 8.6, 2.6, cut=True); sc.cyl(x, .3, 5.8, 7.9, 2.4)
        g.side([(x - 1.25, 1.4), (x + 1.25, 1.4), (x + 1.25, 4.2), (x - 1.25, 4.2)], -.5, 3.6, cut=True); tp.box(x - .4, -.4, -3.4, x + .4, .4, .4)
    M['KF350-3.5-2P'] = {'green': g, 'steel': sc, 'silver': tp}
    # Amass XT30PW-M: yellow housing with two gold pins that turn down through the board
    y0, y1 = 4.1, 13.1; w = S().side([(-7.45, 0), (2.45, 0), (2.45, 3.6), (1.05, 5.2), (-6.05, 5.2), (-7.45, 3.6)], y0, y1).side([(-6.65, .8), (1.65, .8), (1.65, 3.4), (.75, 4.4), (-5.75, 4.4), (-6.65, 3.4)], y0 + 2, y1 + .1, cut=True)
    w.box(-8.15, 9, 0, -7.4, 11.1, 2.6).box(2.4, 9, 0, 3.15, 11.1, 2.6)
    pp = S(); [pp.pin([(x, y1 - 1, 2.6), (x, 0, 2.6), (x, 0, -3.2)], 1.7) for x in (0, -5)]
    M['AMASS_XT30PW-M_1x02_P2.50mm_Horizontal'] = {'yellow': w, 'gold': pp}
    return M


if __name__ == '__main__':
    root = sys.argv[1]
    for name, parts in models().items():
        d = os.path.join(root, name, 'project'); os.makedirs(d, exist_ok=True)
        a = ['partdown 3', f'assembly "{name}" {{']
        for col, s in parts.items():
            open(f'{d}/{col}.part.txt', 'w').write(s.text(col, col.capitalize())); a.append(f'  use {col}_part = part("{col}.part")')
        first = list(parts)[0]
        open(f'{d}/main.asm.txt', 'w').write('\n'.join(a) + '\n}\n')
        open(f'{d}/manifest.txt', 'w').write('{"kernel":3,"assets":1,"revision":1}\n')
        open(f'{d}/design.json', 'w').write(json.dumps({'v': 1, 'title': name[:40], 'units': 'engineering'}))
