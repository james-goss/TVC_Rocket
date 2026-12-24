"""USB, servo and landing motor igniter sheets."""
from base import S


def usb():
    s = S('USB: programming and flight log download', 'usb.kicad_sch')
    s.notes(['The plug works both ways up: the A contacts carry the signals one way, the B contacts the other way, and each pair is joined.',
             'R26 and R27 tell the charger or laptop to supply 5 V, one for each way up. U7 protects the data wires from static.',
             'USB_SENSE is about 3.4 V while a cable is plugged in, so the software can refuse to arm or launch.',
             'Hold BOOT (SW2, computer sheet) while plugging in to load new software over USB.'])
    s.box(15.24, 27.94, 281.94, 116.84, 'USB-C socket (works both ways up) and static protection')
    s.part('J8', (30.48, 45.72))
    vb, c1, c2, dm, dp = (s.P('J8', n) for n in ('A4', 'A5', 'B5', 'B7', 'A6'))
    xb = 60.96
    s.nc(s.P('J8', 'A8')); s.nc(s.P('J8', 'B8'))
    gs = [s.P('J8', n) for n in ('SH', 'A1', 'A12', 'B1', 'B12')]
    yg = gs[0][1] + 2.54
    for p in gs: s.wire(p, (p[0], yg))
    s.wire((gs[0][0], yg), (gs[-1][0], yg)); s.gnd((gs[2][0], yg))
    # the two rows of contacts, joined in pairs
    for n in ('A9', 'B4', 'B9'): s.wire(s.P('J8', n), (xb, s.P('J8', n)[1]))
    s.wire((xb, vb[1]), (xb, s.P('J8', 'B9')[1]))
    for n, main in (('A7', dm), ('B6', dp)):
        p = s.P('J8', n); s.wire(p, (xb, p[1]), (xb, main[1]))
    s.wire(vb, (226.06, vb[1])); s.hl('USB_5V', (226.06, vb[1]), 'output', side='right')
    # current-advertising resistors, the lower pin takes the nearer one so nothing crosses
    s.wire(c2, (66.04, c2[1])); s.vpart('R27', 66.04, c2[1]); s.gnd((66.04, c2[1] + 7.62))
    s.wire(c1, (83.82, c1[1]), (83.82, c2[1])); s.vpart('R26', 83.82, c2[1]); s.gnd((83.82, c2[1] + 7.62))
    s.part('U7', (127.0, dm[1] - 5.08), refpos=(149.86, dm[1] - 7.62), valpos=(149.86, dm[1] - 5.08), justify='left')
    s.wire(dm, s.P('U7', 1)); s.wire(dp, s.P('U7', 3))
    v = s.P('U7', 'VBUS'); s.wire(v, (v[0], vb[1])); s.gnd(s.P('U7', 'GND'))
    for pin, net in ((6, 'USB_DM'), (4, 'USB_DP')):
        p = s.P('U7', pin); s.wire(p, (226.06, p[1])); s.hl(net, (226.06, p[1]), 'bidirectional', side='right')
    # is a cable plugged in?
    ys = round(vb[1] + 7.62, 4)
    s.vpart('R28', 193.04, vb[1]); s.vpart('R29', 193.04, ys); s.gnd((193.04, ys + 7.62))
    s.wire((193.04, ys), (226.06, ys)); s.hl('USB_SENSE', (226.06, ys), 'output', side='right')
    s.finish()
    return s


def servos():
    s = S('Servos: four plugs on battery power', 'servos.kicad_sch')
    s.notes(['The servos run straight from the battery (8.4 V at most). KST X08H Plus servos are rated for it.',
             'U10 turns the computer\'s 3.3 V signals into 5 V ones. KST asks for at least 3.3 V, so 3.3 V alone leaves no margin.',
             'R13 to R16 hold each signal low while the computer starts, so the servos should not twitch.',
             'R9 to R12 (100 ohm) protect the computer if a servo wire is shorted.'])
    s.box(15.24, 27.94, 195.58, 165.1, 'Servo signals and plugs')
    s.box(203.2, 27.94, 281.94, 165.1, 'Battery power for the servos')
    xr = 180.34
    ys = [55.88 + 27.94 * i for i in range(4)]
    s.part('U10', (63.5, ys[0] - 7.62), refpos=(63.5, ys[-1] - 5.08), valpos=(63.5, ys[-1] - 2.54), justify='left')
    v = s.P('U10', 'VCC'); yv = v[1] - 7.62
    s.wire(v, (v[0], yv), (88.9, yv)); s.rail('+5V', (v[0], yv)); s.vpart('C36', 88.9, yv); s.gnd((88.9, yv + 7.62))
    es = [s.P('U10', n) for n in ('1', '4', '10', '13', '7')]
    for p in es: s.wire(p, (p[0], p[1] + 2.54))
    s.wire((es[0][0], es[0][1] + 2.54), (es[-1][0], es[0][1] + 2.54)); s.gnd((es[2][0], es[0][1] + 2.54))
    for i, y in enumerate(ys):
        s.hl('SERVO_%d' % (i + 1), (38.1, y), 'input')
        a, b = s.P('U10', '%dA' % (i + 1)), s.P('U10', '%dY' % (i + 1))
        s.wire((38.1, y), a)
        s.vpart('R%d' % (13 + i), 46.99, y); s.gnd((46.99, y + 7.62))
        s.wire(b, (93.98, y)); s.hpart('R%d' % (9 + i), 93.98, y, refpos=(97.79, y - 5.08), valpos=(97.79, y - 2.54))
        j = 'J%d' % (3 + i)
        s.part(j, (119.38, y - 5.08))
        s.wire((101.6, y), s.P(j, 1))
        plus, minus = s.P(j, 2), s.P(j, 3)
        s.wire(plus, (xr, plus[1])); s.wire(minus, (149.86, minus[1]), (149.86, minus[1] + 2.54)); s.gnd((149.86, minus[1] + 2.54))
    top = s.P('J3', 2)[1]; bot = s.P('J6', 2)[1]
    s.wire((xr, top), (xr, bot)); s.wire((xr, top), (xr, top - 5.08)); s.lbl('VBAT', (xr, top - 5.08))
    y = 58.42
    s.hl('VBAT', (218.44, y), 'input'); s.wire((218.44, y), (254.0, y))
    s.vpart('C26', 231.14, y); s.gnd((231.14, y + 7.62))
    s.vpart('C27', 254.0, y); s.gnd((254.0, y + 7.62))
    s.finish()
    return s


def igniter():
    s = S('Landing motor igniter', 'igniter.kicad_sch')
    s.notes(['Nothing can fire unless all three are on: the arming switch, Q2 and Q4.',
             'Pin in = switch open = safe. Pull the pin out to arm.',
             'Q5 (power sheet) blocks a battery wired backwards. Without it, one could light the motor through Q2 and Q4.',
             'R17 (2512 size, 2 W) limits the current to about 4 A. Software sends one 50 ms pulse.',
             'R23 sends about 25 uA through the igniter, so the computer can see it is connected.'])
    s.box(15.24, 27.94, 281.94, 99.06, 'Firing path, left to right: arming pin, Q2, igniter, Q4')
    y = 48.26
    s.part('SW1', (45.72, y + 2.54), refpos=(45.72, 40.64), valpos=(45.72, 43.18))
    com, nc, no = s.P('SW1', 1), s.P('SW1', 3), s.P('SW1', 2)
    s.hl('VBAT', (33.02, com[1]), 'input'); s.wire((33.02, com[1]), com); s.nc(no)
    s.wire(nc, (93.98, y))
    s.vpart('R21', 63.5, y); s.vpart('R22', 63.5, y + 7.62); s.gnd((63.5, y + 15.24))
    s.wire((63.5, y + 7.62), (81.28, y + 7.62)); s.vpart('C28', 76.2, y + 7.62); s.gnd((76.2, y + 15.24))
    s.hl('ARMED_SENSE', (81.28, y + 7.62), 'output', side='right')
    s.hpart('R17', 93.98, y, refpos=(97.79, y - 5.08), valpos=(97.79, y - 2.54))
    s.part('Q2', (127.0, y + 2.54), rot=270, mirror=True, refpos=(127.0, y - 6.35), valpos=(127.0, y - 3.81))
    src, dr, gate = s.P('Q2', 'S'), s.P('Q2', 'D'), s.P('Q2', 'G')
    s.wire((101.6, y), src)
    s.vpart('R18', 114.3, y); s.wire((114.3, y + 7.62), gate)
    s.part('Q3', (gate[0] - 2.54, y + 25.4), refpos=(gate[0] + 3.81, y + 24.13), valpos=(gate[0] + 3.81, y + 26.67), justify='left')
    s.wire(gate, s.P('Q3', 'D')); s.gnd(s.P('Q3', 'S'))
    g3 = s.P('Q3', 'G')
    s.hl('IGN_HIGH', (99.06, g3[1]), 'input'); s.wire((99.06, g3[1]), g3)
    s.vpart('R19', 106.68, g3[1]); s.gnd((106.68, g3[1] + 7.62))
    s.part('J7', (210.82, y - 5.08))
    a, b = s.P('J7', 1), s.P('J7', 2)
    s.wire(dr, a)
    s.vpart('R23', 157.48, y - 7.62); s.rail('+3V3', (157.48, y - 7.62))
    xq = 193.04
    s.wire(b, (xq, b[1]))
    s.part('Q4', (xq - 2.54, y + 25.4), refpos=(xq + 3.81, y + 24.13), valpos=(xq + 3.81, y + 26.67), justify='left')
    s.wire((xq, b[1]), s.P('Q4', 'D')); s.gnd(s.P('Q4', 'S'))
    g4 = s.P('Q4', 'G')
    s.hl('IGN_LOW', (170.18, g4[1]), 'input'); s.wire((170.18, g4[1]), g4)
    s.vpart('R20', 177.8, g4[1]); s.gnd((177.8, g4[1] + 7.62))
    ys = y + 12.7
    s.wire((xq, ys), (223.52, ys))
    s.vpart('R24', 223.52, ys); s.vpart('R25', 223.52, ys + 7.62); s.gnd((223.52, ys + 15.24))
    s.wire((223.52, ys + 7.62), (246.38, ys + 7.62)); s.vpart('C29', 238.76, ys + 7.62); s.gnd((238.76, ys + 15.24))
    s.hl('IGN_SENSE', (246.38, ys + 7.62), 'output', side='right')
    # what the two readings mean
    s.box(15.24, 106.68, 281.94, 165.1, 'What the computer sees (battery at 7.4 V)')
    rows = [('Situation', 'ARMED_SENSE', 'IGN_SENSE'),
            ('Pin in, igniter connected', 'under 0.3 V', 'about 0.2 V'),
            ('Pin in, no igniter', 'under 0.3 V', '0 V'),
            ('Pin out, igniter connected', 'about 2.3 V', 'about 0.25 V'),
            ('Q2 on, Q4 off (never in flight)', 'about 2.3 V', 'about 2.3 V'),
            ('Q2 and Q4 on: fires', 'about 2.3 V', 'near 0 V')]
    for i, r in enumerate(rows):
        for j, t in enumerate(r):
            s.text(t, (30.48 + (0, 88.9, 139.7)[j], 121.92 + i * 7.62), 1.524, bold=i == 0)
    s.finish()
    return s
