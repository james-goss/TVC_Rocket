"""Block diagram: every sheet pin is joined to another block by a real wire."""
from base import S
import sheets, sheets_io, sheets_mcu


def build():
    r = S('Landing rocket flight controller', 'flight-controller.kicad_sch')
    out = []
    I, O, B = 'input', 'output', 'bidirectional'

    def block(sh, name, at, size, pins, page, about):
        su, locs = r.sheet(sh.file, name, at, size, pins, str(page))
        out.append((sh, '/%s/%s' % (r.uuid, su)))
        r.anchors += list(locs.values())
        for k, t in enumerate(about):
            r.text(t, (at[0] + size[0] / 2, at[1] + size[1] / 2 + (k - (len(about) - 1) / 2) * 3.81), 1.524, justify=None)
        return locs
    L = lambda n, sh, off: (n, sh, 'left', off)
    R = lambda n, sh, off: (n, sh, 'right', off)
    xa, xb, xc, y0 = 30.48, 114.3, 213.36, 33.02
    us = block(sheets_io.usb(), 'USB', (xa, y0), (45.72, 25.4),
               [R('USB_DP', B, 5.08), R('USB_DM', B, 8.89), R('USB_SENSE', O, 12.7), R('USB_5V', O, 20.32)], 2, ['USB-C plug,', 'either way up'])
    pw = block(sheets.power(), 'Power', (xa, 71.12), (45.72, 25.4),
               [R('USB_5V', I, 5.08), R('VBAT_SENSE', O, 17.78), L('VBAT', O, 12.7)], 3, ['Battery in', '5 V, 3.3 V out'])
    ig = block(sheets_io.igniter(), 'Landing motor igniter', (xa, 109.22), (45.72, 27.94),
               [R('ARMED_SENSE', O, 7.62), R('IGN_SENSE', O, 11.43), R('IGN_HIGH', I, 15.24), R('IGN_LOW', I, 19.05), L('VBAT', I, 13.97)], 4, ['Arming pin', 'Firing'])
    imu = ['IMU_CS_ACCEL', 'IMU_CS_GYRO', 'IMU_SCK', 'IMU_MOSI', 'IMU_MISO', 'IMU_INT_ACCEL', 'IMU_INT_GYRO']
    groups = [imu, ['BARO_CS', 'BARO_SCK', 'BARO_MOSI', 'BARO_MISO'], ['GPS_RX', 'GPS_TX'], ['LOG_CS', 'LOG_SCK', 'LOG_MOSI', 'LOG_MISO'],
              ['SERVO_1', 'SERVO_2', 'SERVO_3', 'SERVO_4']]
    off, k = {}, 5.08
    for gi, g in enumerate(groups):
        if gi == 4: k += 11.43
        for n in g: off[n] = round(k, 4); k += 3.81
        k += 2.54
    to_mcu = {'IMU_MISO', 'IMU_INT_ACCEL', 'IMU_INT_GYRO', 'BARO_MISO', 'GPS_TX', 'LOG_MISO'}
    cp = block(sheets_mcu.computer(), 'Computer', (xb, y0), (48.26, 116.84),
               [L('USB_DP', B, 5.08), L('USB_DM', B, 8.89), L('USB_SENSE', I, 12.7), L('VBAT_SENSE', I, 55.88), L('ARMED_SENSE', I, 83.82), L('IGN_SENSE', I, 87.63),
                L('IGN_HIGH', O, 91.44), L('IGN_LOW', O, 95.25)] + [R(n, I if n in to_mcu else O, v) for n, v in off.items()], 5, [])
    se = block(sheets_mcu.sensors(), 'Sensors and flight log', (xc, y0), (48.26, 81.28),
               [L(n, O if n in to_mcu else I, v) for n, v in off.items() if not n.startswith('SERVO')], 6, [])
    ys = off['SERVO_1']
    sv = block(sheets_io.servos(), 'Servos', (xc, y0 + ys - 5.08), (48.26, 27.94),
               [L(n, I, round(off[n] - ys + 5.08, 4)) for n in groups[4]] + [L('VBAT', I, 22.86)], 7, [])
    for n in ('USB_DP', 'USB_DM', 'USB_SENSE'): r.wire(us[n], cp[n])
    x = 86.36
    r.wire(us['USB_5V'], (x, us['USB_5V'][1]), (x, pw['USB_5V'][1]), pw['USB_5V'])
    r.wire(pw['VBAT_SENSE'], cp['VBAT_SENSE'])
    for n in ('ARMED_SENSE', 'IGN_SENSE', 'IGN_HIGH', 'IGN_LOW'): r.wire(ig[n], cp[n])
    for n in off: r.wire(cp[n], (sv if n.startswith('SERVO') else se)[n])
    # battery power: down the left side, then under the computer to the servos
    xl, yb, xs = 20.32, 154.94, 198.12
    r.wire(pw['VBAT'], (xl, pw['VBAT'][1]), (xl, yb), (xs, yb), (xs, sv['VBAT'][1]), sv['VBAT'])
    r.wire((xl, ig['VBAT'][1]), ig['VBAT'])
    r.lbl('VBAT', (91.44, yb))
    r.notes(['Each block is its own sheet: double-click to open it. Every signal between blocks is a wire on this page.',
             'VBAT is battery power (up to 8.4 V). It feeds the servos and the igniter directly.',
             '5 V, 3.3 V and ground reach every sheet through their power symbols.'], at=(17.78, 166.37))
    r.finish()
    return r, out
