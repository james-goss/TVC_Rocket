"""Copper areas, hand-drawn tracks, vias, keep-outs and lettering. Same millimetres as placement.py."""
import math

# battery copper on the power layer and underneath. Kept 5 mm or wider all the way to the servo plugs.
VBAT_PLANE = [(-13.6, 12), (-5, 12), (-2, 17.2), (8, 17.4), (15.2, 16.4), (17.0, 11), (17.0, -4.6), (20.2, -4.6), (20.2, -7.6), (22.9, -7.6), (22.9, 9.5), (24.2, 10.5), (24.2, 19.6), (21.6, 20.2), (16.4, 20.9), (15.2, 21.6), (15.2, 25.6),
              (3.4, 25.6), (3.4, 35.1), (-3.4, 35.1), (-3.4, 23.6), (-13.6, 18.4)]
# net, points: wide copper on top, where the big currents run
TOP = [
    ('Net-(J1-+)', [(-23.5, 10.9), (-15.9, 10.9), (-15.9, 16.1), (-23.5, 16.1)]),
    ('/VBAT', [(-13.1, 12.3), (-6.9, 12.3), (-6.9, 13.95), (-5.8, 14.05), (-5.8, 14.45), (-8.2, 14.45), (-10.35, 14.5), (-10.35, 16.1), (-13.1, 16.1)]),
    ('/VBAT', [(18.6, 11.7), (22.4, 11.7), (22.4, 15.1), (18.6, 15.1)]),
    ('Net-(U1-SW)', [(-5.1, 14.62), (-2.5, 14.45), (-1.5, 13.35), (-.35, 13.35), (-.35, 17.05), (-1.5, 17.05), (-2.3, 15.35), (-5.1, 15.0)]),
    ('/Power/5V_BATTERY', [(1.5, 13.3), (4.2, 12.85), (8.2, 12.95), (8.2, 14.4), (9.85, 14.45), (9.85, 14.85), (7.8, 14.95), (5.8, 17.3), (4.2, 17.3), (1.5, 17.1)]),
    ('+5V', [(8.8, 15.15), (11.6, 15.15), (13.4, 13.95), (14.8, 13.95), (14.8, 12.4), (15.6, 12.4), (15.6, 14.0), (16.8, 14.0), (16.8, 12.4), (17.55, 12.4), (17.55, 14.2), (16.6, 14.6), (16.6, 15.9), (13.6, 15.5), (13.6, 17.4), (12.2, 17.4), (12.2, 15.8), (8.8, 15.55)]),
    ('+3V3', [(12.7, 8.1), (16.3, 8.1), (16.3, 9.6), (15.8, 11.4), (14.6, 11.4), (14.2, 9.9), (12.7, 9.9)]),
    ('Net-(SW1-NC)', [(-1, 22.5), (5.9, 22.2), (5.9, 25.6), (4.4, 25.6), (3, 24.7), (-1, 24.6)]),
    ('Net-(Q2-S)', [(10.5, 22.2), (10.9, 20.25), (11.6, 20.25), (11.8, 22.6), (12.1, 23.4), (13.85, 23.5), (13.85, 24.3), (12.2, 25.6), (10.5, 25.6)]),
    ('Net-(J7-A)', [(14.2, 22.6), (16, 21.4), (19.4, 21.4), (19.4, 23.5), (16, 23.8), (14.2, 23.3)]),
    ('Net-(J7-B)', [(13.8, 27.75), (16, 24.9), (19.4, 24.9), (19.4, 27), (17, 28.7), (13.8, 28.45)]),
]
VIAS = [('/VBAT', x, y) for x, y in ((-10.7, 12.6), (-10.7, 13.3), (-10.7, 14), (-10.7, 14.7), (-10.7, 15.4), (-10, 12.6), (-9.3, 12.6), (-8.6, 12.6),
                                     (19.4, 12.1), (20.5, 12.1), (21.6, 12.1), (19.4, 14.7), (20.5, 14.7), (21.6, 14.7))]
VIAS += [('+3V3', x, y) for x, y in ((14.4, 8.6), (15.1, 8.6), (15.8, 8.6), (14.75, 9.3), (15.5, 9.3))]
VIAS += [('GND', x, y) for x, y in ((11.6, 29.6), (12.3, 30.0), (13.0, 30.0), (13.7, 29.6), (25.0, 12.1), (26.8, 12.1), (25.0, 14.7), (26.8, 14.7), (16.2, 11.8), (16.2, 11.1), (16.2, 10.4), (-6.3, 15.6), (-7.6, 15.9), (-8.3, 15.9),
                                    (-9.0, 16.9), (-9.8, 16.9), (4.4, 10.4), (5.6, 10.4), (4.4, 19.7), (5.6, 19.7), (12.1, 10.0), (13.1, 10.7))]
DP, DM, UP, UM = '/Computer/USB_DP', '/Computer/USB_DM', 'Net-(J8-D+-PadA6)', 'Net-(J8-D--PadA7)'
LINES = [(UP, .2, [(.25, -27.605), (.25, -28.65), (-.75, -28.65), (-.75, -25.75), (-.95, -25.55), (-.95, -24.737)]),
         (UM, .2, [(-.25, -27.605), (-.25, -26.4), (.75, -26.4)]), (UM, .2, [(.75, -27.605), (.75, -25.75), (.95, -25.55), (.95, -24.737)]),
         (DP, .2, [(-.95, -22.463), (-.95, -20.9), (-4.15, -17.7), (-11.78, -17.7)]),
         (DM, .2, [(.95, -22.463), (.95, -22.1), (-3.8, -17.35), (-10.6, -17.35), (-10.75, -17.2), (-11.78, -17.2)])]


def rot(pts, a):
    c, s = math.cos(a), math.sin(a); return [(x * c - y * s, x * s + y * c) for x, y in pts]


circle = lambda x, y, r: [(x + r * math.cos(i * math.pi / 8), y + r * math.sin(i * math.pi / 8)) for i in range(16)]
POSTS = [rot([(29, -3.1), (35.6, -3.1), (35.6, 3.1), (29, 3.1)], math.radians(a)) for a in (0, 108, -108)]     # the rocket's posts press here from below
HEADS = [circle(32.5 * math.cos(math.radians(a)), 32.5 * math.sin(math.radians(a)), 2.6) for a in (0, 108, -108)]
GPS_IN = [(-5.6, -5.6), (5.6, -5.6), (5.6, 5.6), (-5.6, 5.6)]
NOISY = [(-10.2, 11.9), (2.8, 11.9), (2.8, 17.5), (-10.2, 17.5)]      # the 5 V converter: other tracks go round it
IMU_IN = [(-19.2, -2.6), (-15.8, -2.6), (-15.8, -1.0), (-19.2, -1.0)]


def add(m, b, tracks):
    import pcbnew
    F, B, I1, I2 = m.F, m.B, m.I1, m.I2
    for k in range(3):
        m.keepout(b, [B], POSTS[k], name='Post under the board'); m.keepout(b, [F], HEADS[k], name='Screw head')
    full = m.disc(35.6, -34.9)
    m.zone(b, 'GND', [I1], full, 0, name='Ground plane'); m.zone(b, '+3V3', [I2], full, 0, name='3.3 V plane'); m.zone(b, '/VBAT', [I2], VBAT_PLANE, 5, name='Battery plane')
    m.zone(b, 'GND', [F, B], full, 0, name='Ground fill'); m.zone(b, '/VBAT', [B], VBAT_PLANE, 5, name='Battery fill')
    for i, (net, pts) in enumerate(TOP): m.zone(b, net, [F], pts, 10 + i, solid=True, name=net)
    for z in b.Zones():      # thick spokes where thick wires are soldered
        if z.GetNetname() in ('GND', '/VBAT') and not z.GetIsRuleArea(): z.SetThermalReliefSpokeWidth(m.mm(.5)) if z.GetNetname() == '/VBAT' else None
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH: p.SetLocalClearance(m.mm(.3))
        if f.GetReference() in ('J1', 'SW1'):
            for p in f.Pads(): p.SetLocalThermalSpokeWidthOverride(m.mm(1.2)); p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        if f.GetReference() in ('Q4', 'Q5', 'C26', 'C5', 'C6', 'C1', 'U9', 'U1'):
            for p in f.Pads():
                if p.GetNetname() == 'GND' and p.GetSize().x > m.mm(.5): p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    def seg(net, lay, x1, y1, x2, y2, w):
        t = pcbnew.PCB_TRACK(b); t.SetStart(m.V(x1, y1)); t.SetEnd(m.V(x2, y2)); t.SetWidth(m.mm(w)); t.SetLayer(lay); t.SetNet(b.FindNet(net)); b.Add(t)
    def via(net, x, y, d=.5):
        v = pcbnew.PCB_VIA(b); v.SetPosition(m.V(x, y)); v.SetWidth(m.mm(d)); v.SetDrill(m.mm(.3)); v.SetNet(b.FindNet(net)); b.Add(v)
    for n, w, p in LINES:
        for a, c in zip(p, p[1:]): seg(n, F, *a, *c, w)
    for n, x, y in VIAS: via(n, x, y)
    if tracks:
        for n, l, x1, y1, x2, y2, w in tracks['seg']: seg(n, B if l else F, x1, y1, x2, y2, w)
        for n, x, y, d in tracks['via']: via(n, x, y, d)
    lettering(m, b)
    if tracks:
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())


TOP_TEXT = [('TVC ROCKET', -15.5, 22.6, 1.8), ('FLIGHT COMPUTER', -15.5, 25.0, 1.1), ('REV A', -15.5, 26.8, 1.0), ('THIS SIDE', -24, 7.4, 1.0), ('FACES THE NOSE', -24, 9.0, 1.0),
            ('USB', 7.9, -31.8, 1.0), ('BOOT', 19.6, -26.9, 1.0), ('PROGRAM', 11.6, -18.2, .9), ('GPS', 0, 0, 2.0)]
UNDER_TEXT = [('STEER 1', 13.2, -6, 1.0), ('STEER 2', 13.2, -2, 1.0), ('CLAW LEFT', 12.6, 2, 1.0), ('CLAW RIGHT', 12.2, 6, 1.0), ('S', 19, -8.8, 1.0), ('+', 21.54, -8.8, 1.2), ('-', 24.08, -8.8, 1.2),
              ('BATTERY', -24, 18.6, 1.2), ('2 CELL, 8.4 V MAX', -21.5, 20.6, 1.0), ('LANDING MOTOR', 8.4, 24.4, 1.0), ('IGNITER', 8.4, 26.0, 1.0), ('WIRE HOLES', 8.0, 28.5, .9), ('FACE THIS SIDE', 8.0, 29.9, .9), ('ARMING SWITCH', -10.6, 26.2, 1.0), ('PIN IN = SAFE', -10.6, 27.9, 1.0)]


def lettering(m, b):
    """Big labels by hand, then every part's number in the nearest free spot."""
    import pcbnew
    F, Bk = m.SILK, m.BSILK; box = lambda q: (q.GetLeft(), q.GetTop(), q.GetRight(), q.GetBottom())
    for lay, items in ((F, TOP_TEXT), (Bk, UNDER_TEXT)):
        for s, x, y, h in items: m.text(b, s, x, y, h, lay)
    for lay, cu in ((F, m.F), (Bk, m.B)):
        used = [box(d.GetBoundingBox()) for d in b.GetDrawings() if d.GetLayer() == lay]; g = m.mm(.12)
        body = {}
        for f in b.GetFootprints():
            for p in f.Pads():
                if p.IsOnLayer(cu) or p.GetDrillSize().x: used.append(box(p.GetBoundingBox()))
            for d in f.GraphicalItems():
                if d.GetLayer() == lay: used.append(box(d.GetBoundingBox())) if f.GetReference() not in ('J8',) else None
            if (f.GetLayer() == cu): body[f.GetReference()] = box(f.GetCourtyard(pcbnew.F_CrtYd if cu == m.F else pcbnew.B_CrtYd).BBox())
        missed = []
        for ref, bb in sorted(body.items(), key=lambda kv: (kv[1][2] - kv[1][0]) * (kv[1][3] - kv[1][1])):
            if ref[0] == 'H' or ref == 'U5': continue
            f = b.FindFootprintByReference(ref); t = f.Reference(); t.SetTextSize(pcbnew.VECTOR2I(m.mm(.7), m.mm(.7))); t.SetTextThickness(m.mm(.1)); t.SetLayer(lay); t.SetVisible(True); t.SetKeepUpright(True)
            others = [v for k, v in body.items() if k != ref]; best = None
            cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
            for ang in (0, 90):
                t.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T)); t.SetPosition(pcbnew.VECTOR2I(int(cx), int(cy))); q = box(t.GetBoundingBox()); w, h = (q[2] - q[0]) / 2, (q[3] - q[1]) / 2
                for k in range(0, 9):
                    e = m.mm(.02 + .15 * k)
                    for dx, dy in ((0, -1), (0, 1), (1, 0), (-1, 0), (.6, -1), (-.6, -1), (.6, 1), (-.6, 1), (1, .7), (1, -.7), (-1, .7), (-1, -.7)):
                        x = cx + dx * ((bb[2] - bb[0]) / 2 + w + e) if abs(dx) == 1 else cx + dx * (bb[2] - bb[0]) / 2
                        y = cy + dy * ((bb[3] - bb[1]) / 2 + h + e) if abs(dy) == 1 else cy + dy * (bb[3] - bb[1]) / 2
                        r = (x - w, y - h, x + w, y + h); far = max(math.hypot(a / 1e6 - m.CX, c / 1e6 - m.CY) for a in (r[0], r[2]) for c in (r[1], r[3]))
                        if far > 35.2 or r[1] / 1e6 - m.CY < -34.8: continue
                        if any(r[0] < u[2] + g and r[2] > u[0] - g and r[1] < u[3] + g and r[3] > u[1] - g for u in used): continue
                        if any(r[0] < u[2] and r[2] > u[0] and r[1] < u[3] and r[3] > u[1] for u in others): continue
                        c = k * 2 + (3 if ang else 0) + (abs(dx) + abs(dy) > 1)
                        if best is None or c < best[0]: best = (c, x, y, ang, r)
            if best is None: t.SetVisible(False); missed.append(ref); continue
            t.SetTextAngle(pcbnew.EDA_ANGLE(best[3], pcbnew.DEGREES_T)); t.SetPosition(pcbnew.VECTOR2I(int(best[1]), int(best[2]))); used.append(best[4])
        if missed: print('no room for the number of', ' '.join(missed))
