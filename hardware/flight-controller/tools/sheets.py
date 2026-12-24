"""The flight controller's sheets, one function each."""
from base import S


def power():
    s = S('Power: battery in, 3.3 V out', 'power.kicad_sch')
    s.notes(['Battery: 2S LiPo, 6.0 to 8.4 V. XT30 pin 1 is minus, pin 2 is plus.',
             'USB runs only the 3.3 V parts. It never powers the servos or the igniter.',
             '10u and 22u capacitors are 0805, 25 V. All other small parts are 0402.',
             'R1 and R2 set 0.8 V x (1 + 31.6 / 10) = 3.33 V. Switching at 500 kHz.'])
    # ---- battery ----
    s.box(15.24, 27.94, 124.46, 91.44, 'Battery input and voltage reading')
    s.part('J1', (25.4, 45.72))
    pos, neg = s.P('J1', '2'), s.P('J1', '1')
    y = pos[1]
    s.wire(pos, (96.52, y)); s.hl('VBAT', (96.52, y), 'output', side='right')
    s.flag((53.34, y))
    s.wire(neg, (48.26, neg[1]), (48.26, 68.58)); s.gnd((48.26, 68.58))
    s.wire((48.26, 63.5), (43.18, 63.5)); s.flag((43.18, 63.5), rot=180)
    s.vpart('R3', 66.04, y); s.vpart('R4', 66.04, y + 7.62); s.gnd((66.04, y + 15.24))
    s.wire((66.04, y + 7.62), (96.52, y + 7.62)); s.hl('VBAT_SENSE', (96.52, y + 7.62), 'output', side='right')
    s.vpart('C7', 81.28, y + 7.62); s.gnd((81.28, y + 15.24))
    # ---- holes ----
    s.box(132.08, 27.94, 281.94, 91.44, 'Mounting holes (M2, not connected)')
    for i, h in enumerate(('H1', 'H2', 'H3')):
        x = 152.4 + i * 43.18
        s.part(h, (x, 60.96), refpos=(x + 3.81, 59.69), valpos=(x + 3.81, 62.23), justify='left')
    # ---- 3.3 V supply ----
    s.box(15.24, 97.79, 281.94, 165.1, '3.3 V supply: battery or USB, whichever is higher')
    yi = 116.84
    s.lbl('VBAT', (25.4, yi)); s.wire((25.4, yi), (40.64, yi))
    s.part('D1', (44.45, yi), rot=180, refpos=(44.45, yi - 5.08), valpos=(44.45, yi - 2.54))
    s.hl('USB_5V', (33.02, yi + 15.24), 'input'); s.wire((33.02, yi + 15.24), (40.64, yi + 15.24))
    s.part('D2', (44.45, yi + 15.24), rot=180, refpos=(44.45, yi + 10.16), valpos=(44.45, yi + 12.7))
    s.wire((48.26, yi + 15.24), (54.61, yi + 15.24), (54.61, yi))
    s.part('U1', (101.6, yi - 5.08))
    s.wire((48.26, yi), s.P('U1', 'VIN')); s.flag((91.44, yi))
    s.decap('C1', 63.5, yi); s.decap('C2', 77.47, yi)
    s.nc(s.P('U1', 'EN')); s.nc(s.P('U1', 'RT'))
    ss = s.P('U1', 'SS'); s.wire(ss, (93.98, ss[1])); s.vpart('C3', 93.98, ss[1]); s.gnd((93.98, ss[1] + 7.62))
    s.gnd(s.P('U1', 'GND'))
    bst, sw, fb = s.P('U1', 'BST'), s.P('U1', 'SW'), s.P('U1', 'FB')
    s.wire(bst, (132.08, bst[1]))
    s.hpart('C4', 132.08, bst[1], refpos=(135.89, bst[1] - 6.35), valpos=(135.89, bst[1] - 3.81))
    s.wire((139.7, bst[1]), (143.51, bst[1]), (143.51, sw[1]))
    s.wire(sw, (149.86, sw[1]))
    s.hpart('L1', 149.86, sw[1], refpos=(153.67, sw[1] - 5.08), valpos=(153.67, sw[1] - 2.54))
    yo = sw[1]
    s.wire((157.48, yo), (243.84, yo))
    s.vpart('R1', 172.72, yo); s.vpart('R2', 172.72, yo + 7.62); s.gnd((172.72, yo + 15.24))
    s.wire(fb, (172.72, fb[1]))
    s.decap('C5', 195.58, yo); s.decap('C6', 214.63, yo)
    s.flag((231.14, yo)); s.rail('+3V3', (243.84, yo))
    s.finish()
    return s
