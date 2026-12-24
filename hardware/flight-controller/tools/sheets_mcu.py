"""Computer sheet, sensor sheet and the block diagram."""
from base import S


def computer():
    s = S('Computer: STM32H562 at 250 MHz', 'computer.kicad_sch', paper='A3')
    s.notes(['Every supply pin has its own 100 nF capacitor right beside it. C16 and C17 (2.2 uF) serve the processor core.',
             'No crystal: the chip has its own clock, trimmed over USB when plugged in.',
             'The two igniter pins sit on different ports (PC3 and PA1), so one bad write cannot turn both on.',
             'Load software over USB (hold BOOT while plugging in) or through the J2 pads with a TC2030 cable.',
             'The GPS is on PA0 and PB8 because the chip\'s USB loader also listens on PA3, and GPS chatter there could stop it.'], at=(203.2, 205.74))
    s.box(15.24, 20.32, 403.86, 190.5, 'Processor, its capacitors, programming pads and BOOT button')
    X, Y = 170.18, 60.96
    s.part('U2', (X, Y), refpos=(X, Y - 3.81), valpos=(X, Y - 1.27), justify='left')
    # ---- supply pins, each with its own capacitor ----
    yr = Y - 20.32
    caps = [('C8', 1), ('C9', 19), ('C10', 32), ('C11', 48), ('C12', 64), ('C13', 13)]
    xs = []
    for c, n in caps:
        x, y = s.P('U2', n); xs.append(x)
        s.wire((x, y), (x, yr)); s.vpart(c, x + 5.08, yr); s.gnd((x + 5.08, yr + 7.62))
    xe = xs[-1] + 20.32
    s.vpart('C14', xe, yr); s.gnd((xe, yr + 7.62))
    s.vpart('C15', xe + 15.24, yr); s.gnd((xe + 15.24, yr + 7.62))
    s.wire((xs[0], yr), (xe + 15.24, yr)); s.rail('+3V3', (xs[0], yr))
    # ---- ground and core capacitors ----
    gs = [s.P('U2', n) for n in (18, 31, 47, 63, 12)]
    yb = gs[0][1] + 2.54
    for p in gs: s.wire(p, (p[0], yb))
    s.wire((gs[0][0], yb), (gs[-1][0], yb)); s.gnd((gs[2][0], yb))
    for c, n in (('C16', 30), ('C17', 62)):
        x, y = s.P('U2', n); s.wire((x, y), (x, y + 2.54)); s.vpart(c, x, y + 2.54); s.gnd((x, y + 10.16))
    # ---- signals to other sheets ----
    xl, xr = X - 27.94, X + 41 * 2.54 + 20.32
    left = [('USB_DP', 45, 'bidirectional'), ('USB_DM', 44, 'bidirectional'), ('USB_SENSE', 42, 'input'), ('VBAT_SENSE', 8, 'input'), ('ARMED_SENSE', 9, 'input'),
            ('IGN_SENSE', 10, 'input'), ('IGN_HIGH', 11, 'output'), ('IGN_LOW', 15, 'output')]
    for net, n, sh in left:
        p = s.P('U2', n); s.wire((xl, p[1]), p); s.hl(net, (xl, p[1]), sh)
    o, i = 'output', 'input'
    right = [('IMU_CS_ACCEL', 20, o), ('IMU_CS_GYRO', 24, o), ('IMU_SCK', 21, o), ('IMU_MOSI', 23, o), ('IMU_MISO', 22, i), ('IMU_INT_ACCEL', 25, i), ('IMU_INT_GYRO', 26, i),
             ('BARO_CS', 33, o), ('BARO_SCK', 34, o), ('BARO_MOSI', 36, o), ('BARO_MISO', 35, i), ('GPS_RX', 14, o), ('GPS_TX', 61, i),
             ('LOG_CS', 54, o), ('LOG_SCK', 51, o), ('LOG_MOSI', 53, o), ('LOG_MISO', 52, i),
             ('SERVO_1', 37, o), ('SERVO_2', 38, o), ('SERVO_3', 39, o), ('SERVO_4', 40, o)]
    for net, n, sh in right:
        p = s.P('U2', n); s.wire(p, (xr, p[1])); s.hl(net, (xr, p[1]), sh, side='right')
    for t, k in (('Motion sensor', 5), ('Height sensor', 12.5), ('GPS', 17.5), ('Flight log', 22.5), ('Servos', 28.5)):
        s.text(t, (xr + 30.48, Y + k * 2.54), 1.524, bold=True, justify='left')
    for n in (2, 3, 4, 5, 6, 16, 17, 28, 29, 43, 50, 56, 57, 58, 59): s.nc(s.P('U2', n))
    # ---- programming pads, wired straight across ----
    sw = s.P('U2', 46)
    s.part('J2', (40.64, sw[1] - 5.08), refpos=(25.4, sw[1] - 1.27), valpos=(25.4, sw[1] + 1.27), justify='left')
    for a, b in ((2, 46), (4, 49), (6, 55), (3, 7)):
        s.wire(s.P('J2', a), s.P('U2', b))
    v, g = s.P('J2', 1), s.P('J2', 5)
    s.rail('+3V3', v); s.gnd(g)
    rst = s.P('U2', 7)
    s.vpart('C18', 116.84, rst[1]); s.gnd((116.84, rst[1] + 7.62))
    # ---- BOOT button ----
    bt = s.P('U2', 60)
    s.part('SW2', (109.22, bt[1]), refpos=(109.22, bt[1] - 6.35), valpos=(109.22, bt[1] - 3.81))
    s.wire((93.98, bt[1]), (104.14, bt[1])); s.rail('+3V3', (93.98, bt[1]))
    s.wire((114.3, bt[1]), bt)
    s.vpart('R5', 134.62, bt[1]); s.gnd((134.62, bt[1] + 7.62))
    # ---- light and buzzer, labels across to their own box ----
    for net, n in (('LED', 27), ('BUZZER', 41)):
        p = s.P('U2', n); s.wire((p[0] - 12.7, p[1]), p); s.lbl(net, (p[0] - 12.7, p[1]))
    s.box(15.24, 198.12, 193.04, 248.92, 'Status light and buzzer')
    y = 220.98
    s.lbl('LED', (27.94, y)); s.wire((27.94, y), (38.1, y))
    s.hpart('R6', 38.1, y, refpos=(41.91, y - 5.08), valpos=(41.91, y - 2.54))
    s.part('D2', (55.88, y), rot=180, refpos=(55.88, y - 5.08), valpos=(55.88, y - 2.54))
    s.wire((45.72, y), (52.07, y)); s.wire((59.69, y), (66.04, y), (66.04, y + 5.08)); s.gnd((66.04, y + 5.08))
    s.lbl('BUZZER', (86.36, y + 10.16))
    s.part('Q1', (114.3, y + 10.16), refpos=(120.65, y + 8.89), valpos=(120.65, y + 11.43), justify='left')
    g1, d1, s1 = s.P('Q1', 'G'), s.P('Q1', 'D'), s.P('Q1', 'S')
    s.wire((86.36, y + 10.16), g1); s.vpart('R7', 101.6, y + 10.16); s.gnd((101.6, y + 17.78)); s.gnd(s1)
    s.part('BZ1', (147.32, y - 10.16))
    bp, bm = s.P('BZ1', 2), s.P('BZ1', 3)
    yt = bp[1]
    s.wire(d1, (d1[0], bm[1]), bm); s.wire((d1[0], yt), bp)
    s.nc(s.P('BZ1', 1))
    s.part('D1', (d1[0], yt + 3.81), rot=270, refpos=(d1[0] - 3.81, yt + 2.54), valpos=(d1[0] - 3.81, yt + 5.08), justify='right')
    s.rail('+3V3', (d1[0], yt))
    s.finish()
    return s


def sensors():
    s = S('Sensors and flight log', 'sensors.kicad_sch')
    s.notes(['U5 sits in the middle of the board with ground all round it. Its unused pins stay open, as its manual says.',
             'U4 needs open air: the body has small holes beside it. Its lid must stay clear of glue and coating.',
             'U3 pin 7 to ground selects the fast four-wire bus (SPI).'], at=(17.78, 175.26))
    W, H = 129.54, 68.58

    def supply(u, pins, xc, cs, up=5.08):
        """3.3 V rail over the chip with each capacitor hanging beside its pin."""
        pts = [s.P(u, p) for p in pins]
        y = round(pts[0][1] - up, 4)
        for p in pts: s.wire(p, (p[0], y))
        s.wire((pts[0][0], y), (xc + 12.7 * (len(cs) - 1), y)); s.rail('+3V3', (pts[0][0], y))
        for k, c in enumerate(cs):
            s.vpart(c, xc + 12.7 * k, y); s.gnd((xc + 12.7 * k, y + 7.62))

    def signals(u, xl, rows):
        for net, pin, sh in rows:
            p = s.P(u, pin); s.wire((xl, p[1]), p); s.hl(net, (xl, p[1]), sh)
    i, o = 'input', 'output'
    # ---- motion ----
    x, y = 15.24, 20.32
    s.box(x, y, x + W, y + H, 'Motion sensor: speed-up and turning')
    s.part('U3', (66.04, 41.91), refpos=(66.04, 81.28), valpos=(66.04, 83.82), justify='left')
    supply('U3', (3, 11), 106.68, ('C19', 'C20'))
    signals('U3', 53.34, [('IMU_CS_ACCEL', 14, i), ('IMU_CS_GYRO', 5, i), ('IMU_SCK', 8, i), ('IMU_MOSI', 9, i), ('IMU_MISO', 15, o),
                          ('IMU_INT_ACCEL', 16, o), ('IMU_INT_GYRO', 12, o)])
    a, b = s.P('U3', 15), s.P('U3', 10); s.wire((58.42, a[1]), (58.42, b[1]), b)
    s.nc(s.P('U3', 1)); s.nc(s.P('U3', 13))
    g = [s.P('U3', n) for n in (7, 4, 6)]
    s.wire(g[0], g[1], g[2]); s.gnd(g[1])
    # ---- height ----
    x = 152.4
    s.box(x, y, x + W, y + H, 'Height sensor: air pressure')
    s.part('U4', (200.66, 41.91), refpos=(200.66, 71.12), valpos=(200.66, 73.66), justify='left')
    supply('U4', (10, 1), 238.76, ('C21', 'C22'))
    signals('U4', 187.96, [('BARO_CS', 6, i), ('BARO_SCK', 2, i), ('BARO_MOSI', 4, i), ('BARO_MISO', 5, o)])
    s.nc(s.P('U4', 7)); s.gnd(s.P('U4', 3))
    # ---- GPS ----
    x, y = 15.24, 95.25
    s.box(x, y, x + W, y + H, 'GPS: where the rocket is')
    s.part('U5', (55.88, 121.92), refpos=(55.88, 156.21), valpos=(55.88, 158.75), justify='left')
    supply('U5', (17, 2), 106.68, ('C23', 'C24'))
    signals('U5', 43.18, [('GPS_RX', 14, i), ('GPS_TX', 13, o)])
    for n in (18, 8, 7, 19, 9, 12, 3): s.nc(s.P('U5', n))
    s.gnd(s.P('U5', 1))
    # ---- log ----
    x = 152.4
    s.box(x, y, x + W, y + H, 'Flight log: 16 MB memory')
    s.part('U6', (208.28, 121.92), refpos=(208.28, 151.13), valpos=(208.28, 153.67), justify='left')
    v = s.P('U6', 8); yr = round(v[1] - 5.08, 4)
    signals('U6', 185.42, [('LOG_CS', 1, i), ('LOG_SCK', 6, i), ('LOG_MOSI', 5, i), ('LOG_MISO', 2, o)])
    cs = s.P('U6', 1)
    s.wire(v, (v[0], yr)); s.rail('+3V3', (v[0], yr)); s.wire((195.58, yr), (256.54, yr))
    s.vpart('R8', 195.58, yr); s.wire((195.58, yr + 7.62), (195.58, cs[1]))
    s.vpart('C25', 256.54, yr); s.gnd((256.54, yr + 7.62))
    wp, hd = s.P('U6', 3), s.P('U6', 7)
    s.wire(wp, (243.84, wp[1]), (243.84, yr)); s.wire(hd, (243.84, hd[1]), (243.84, wp[1]))
    s.gnd(s.P('U6', 4))
    s.finish()
    return s
