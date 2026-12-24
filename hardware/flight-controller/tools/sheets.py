"""The flight controller's sheets, one function each."""
from base import S


def power():
    s = S('Power: battery or USB in, 5 V and 3.3 V out', 'power.kicad_sch', paper='A3')
    s.notes(['Battery: 2S LiPo, 6.0 to 8.4 V. XT30 pin 1 is minus, pin 2 is plus.',
             'USB runs only the 5 V and 3.3 V parts. It cannot reach VBAT, so it never powers the servos or the igniter.',
             'R1 and R2 set 0.8 V x (1 + 51 / 10) = 4.88 V. U1 switches at 500 kHz.',
             'R31 limits the 5 V rail to about 1.2 A. C32 brings it up gently, in about 6 ms.',
             '10u and 22u capacitors are 0805, 25 V. All other small parts are 0402.'], at=(17.78, 215.9))
    # ---- battery ----
    s.box(15.24, 20.32, 210.82, 76.2, 'Battery: plug, block for a backwards battery, voltage reading')
    s.part('J1', (25.4, 38.1))
    pos, neg = s.P('J1', '2'), s.P('J1', '1')
    y = pos[1]
    s.wire(neg, (50.8, neg[1]), (50.8, 66.04)); s.gnd((50.8, 66.04))
    s.wire((50.8, 60.96), (43.18, 60.96)); s.flag((43.18, 60.96), rot=180)
    s.part('Q5', (81.28, y + 2.54), rot=90, refpos=(81.28, y - 6.35), valpos=(81.28, y - 3.81))
    d, g, src = s.P('Q5', '5'), s.P('Q5', '4'), s.P('Q5', '1')
    s.wire(pos, d); s.wire(g, (g[0], g[1] + 2.54)); s.vpart('R30', g[0], g[1] + 2.54); s.gnd((g[0], g[1] + 10.16))
    s.wire(src, (180.34, y)); s.hl('VBAT', (180.34, y), 'output', side='right')
    s.flag((114.3, y))
    s.vpart('R3', 137.16, y); s.vpart('R4', 137.16, y + 7.62); s.gnd((137.16, y + 15.24))
    s.wire((137.16, y + 7.62), (180.34, y + 7.62)); s.hl('VBAT_SENSE', (180.34, y + 7.62), 'output', side='right')
    s.vpart('C7', 157.48, y + 7.62); s.gnd((157.48, y + 15.24))
    # ---- battery to 5 V ----
    s.box(218.44, 20.32, 403.86, 76.2, 'Battery to 5 V')
    yi = 43.18
    s.lbl('VBAT', (226.06, yi))
    s.part('U1', (276.86, yi - 5.08))
    s.wire((226.06, yi), s.P('U1', 'VIN'))
    s.decap('C1', 238.76, yi); s.decap('C2', 252.73, yi)
    s.nc(s.P('U1', 'EN')); s.nc(s.P('U1', 'RT'))
    ss = s.P('U1', 'SS'); s.wire(ss, (266.7, ss[1])); s.vpart('C3', 266.7, ss[1]); s.gnd((266.7, ss[1] + 7.62))
    s.gnd(s.P('U1', 'GND'))
    bst, sw, fb = s.P('U1', 'BST'), s.P('U1', 'SW'), s.P('U1', 'FB')
    s.hpart('C4', bst[0], bst[1], refpos=(bst[0] + 3.81, bst[1] - 6.35), valpos=(bst[0] + 3.81, bst[1] - 3.81))
    xj = round(bst[0] + 11.43, 4)
    s.wire((round(bst[0] + 7.62, 4), bst[1]), (xj, bst[1]), (xj, sw[1]))
    s.wire(sw, (xj, sw[1]), (321.31, sw[1]))
    s.hpart('L1', 321.31, sw[1], refpos=(325.12, sw[1] - 5.08), valpos=(325.12, sw[1] - 2.54))
    yo = sw[1]
    s.wire((328.93, yo), (383.54, yo))
    s.vpart('R1', 337.82, yo); s.vpart('R2', 337.82, yo + 7.62); s.gnd((337.82, yo + 15.24))
    s.wire(fb, (337.82, fb[1]))
    s.decap('C5', 354.33, yo); s.decap('C6', 370.84, yo)
    s.flag((345.44, yo)); s.lbl('5V_BATTERY', (383.54, yo))
    # ---- power chooser ----
    s.box(15.24, 83.82, 243.84, 144.78, 'Power chooser: takes the 5 V from the battery or from USB')
    s.part('U8', (96.52, 99.06))
    in1, in2 = s.P('U8', 'IN1'), s.P('U8', 'IN2')
    s.lbl('5V_BATTERY', (22.86, in1[1])); s.wire((22.86, in1[1]), in1); s.decap('C31', 40.64, in1[1])
    s.hl('USB_5V', (66.04, in2[1]), 'input'); s.wire((66.04, in2[1]), in2); s.flag((81.28, in2[1]))
    s.decap('C30', 73.66, in2[1])
    ctl = [s.P('U8', n) for n in ('PR1', 'CP2', 'OV1', 'OV2')]
    xg = 87.63
    for p in ctl: s.wire(p, (xg, p[1]))
    s.wire((xg, ctl[0][1]), (xg, ctl[-1][1] + 5.08)); s.gnd((xg, ctl[-1][1] + 5.08)); s.gnd(s.P('U8', 'GND'))
    o1, o2, st, sc, il = s.P('U8', '1'), s.P('U8', '8'), s.P('U8', 'ST'), s.P('U8', 'SS'), s.P('U8', 'ILM')
    s.wire(o2, (132.08, o2[1]), (132.08, o1[1])); s.wire(o1, (208.28, o1[1])); s.rail('+5V', (208.28, o1[1]))
    s.decap('C33', 182.88, o1[1])
    s.wire(st, (139.7, st[1])); s.gnd((139.7, st[1]))
    s.wire(sc, (157.48, sc[1])); s.vpart('C32', 157.48, sc[1]); s.gnd((157.48, sc[1] + 7.62))
    s.wire(il, (137.16, il[1])); s.vpart('R31', 137.16, il[1]); s.gnd((137.16, il[1] + 7.62))
    # ---- 5 V to 3.3 V ----
    s.box(251.46, 83.82, 403.86, 144.78, '5 V to 3.3 V for the computer and sensors')
    s.part('U9', (309.88, 99.06))
    vi, en, vo = s.P('U9', 'VIN'), s.P('U9', 'EN'), s.P('U9', 'VOUT')
    s.rail('+5V', (269.24, vi[1])); s.wire((269.24, vi[1]), vi); s.decap('C34', 281.94, vi[1])
    s.wire(en, (299.72, en[1]), (299.72, vi[1]))
    s.nc(s.P('U9', 'NC')); s.gnd(s.P('U9', 'GND'))
    s.wire(vo, (375.92, vo[1])); s.decap('C35', 350.52, vo[1]); s.rail('+3V3', (375.92, vo[1]))
    # ---- what powers what ----
    s.box(15.24, 152.4, 243.84, 205.74, 'What powers what')
    rows = [('Plugged in', '5 V and 3.3 V parts run from', 'Servos and igniter'),
            ('Battery only', 'battery', 'battery'), ('USB only', 'USB', 'no power'),
            ('Both', 'USB, or the battery if USB sags below about 4.4 V', 'battery'),
            ('Battery the wrong way round', 'USB if plugged in (Q5 stays off)', 'no power')]
    for i, r in enumerate(rows):
        for j, t in enumerate(r):
            s.text(t, (25.4 + (0, 66.04, 162.56)[j], 167.64 + i * 7.62), 1.524, bold=i == 0)
    # ---- holes ----
    s.box(251.46, 152.4, 403.86, 205.74, 'Mounting holes (M2, not connected)')
    for i, h in enumerate(('H1', 'H2', 'H3')):
        x = 269.24 + i * 43.18
        s.part(h, (x, 180.34), refpos=(x + 3.81, 179.07), valpos=(x + 3.81, 181.61), justify='left')
    s.finish()
    return s
