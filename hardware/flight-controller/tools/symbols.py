"""Project symbols (FC.kicad_sym): power on top, ground below, inputs left, outputs right.

Each symbol's origin is the top left corner of its box, so pins sit on the 2.54 mm grid.
"""
import re
from sexp import find_block
KSYM = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols'
G = 2.54
f = lambda v: ('%.4f' % v).rstrip('0').rstrip('.') if v else '0'


def pin(typ, x, y, ang, name, num, L=G, hide=False):
    return ('(pin %s line (at %s %s %d) (length %s)%s (name "%s" (effects (font (size 1.27 1.27)))) (number "%s" (effects (font (size 1.27 1.27)))))'
            % (typ, f(x), f(y), ang, f(L), ' (hide yes)' if hide else '', name, num))


def prop(k, v, x, y, hide=False):
    return '(property "%s" "%s" (at %s %s 0) (effects (font (size 1.27 1.27)) (justify left)%s))' % (k, v, f(x), f(y), ' (hide yes)' if hide else '')


def ic(name, w, h, pins, desc, ref='U', sheet='', offset=0.762, vlen=G):
    """w, h in grid steps. pins: (side, step along the side, number(s), name, type); extra numbers are stacked and hidden."""
    o = ['(symbol "%s" (pin_names (offset %s)) (exclude_from_sim no) (in_bom yes) (on_board yes)' % (name, offset),
         prop('Reference', ref, 0, 3.81), prop('Value', name, 0, 1.27), prop('Footprint', '', 0, 0, True),
         prop('Datasheet', sheet, 0, 0, True), prop('Description', desc, 0, 0, True),
         '(symbol "%s_1_1" (rectangle (start 0 0) (end %s %s) (stroke (width 0.254) (type default)) (fill (type background)))' % (name, f(w * G), f(-h * G))]
    for side, pos, nums, nm, typ in pins:
        for i, n in enumerate(str(nums).split()):
            x, y, a = {'L': (-1.5 * G, -pos * G, 0), 'R': (w * G + 1.5 * G, -pos * G, 180), 'T': (pos * G, vlen, 270), 'B': (pos * G, -h * G - vlen, 90)}[side]
            o.append(pin(typ if i == 0 else 'passive', x, y, a, nm, n, vlen if side in 'TB' else 1.5 * G, hide=i > 0))
    o.append(')(embedded_fonts no))')
    return '\n'.join(o)


def mcu():
    """STM32H562RGT6, LQFP-64. Pin numbers are checked against KiCad's own symbol in check.py."""
    b, pw, ps = 'bidirectional', 'power_in', 'passive'
    p = []
    top = [(1, 'VBAT'), (19, 'VDD'), (32, 'VDD'), (48, 'VDD'), (64, 'VDD'), (13, 'VDDA')]
    p += [('T', 8 + 6 * i, n, nm, pw) for i, (n, nm) in enumerate(top)]
    p += [('B', 4 + i, n, nm, pw if n == 18 else ps) for i, (n, nm) in enumerate([(18, 'VSS'), (31, 'VSS'), (47, 'VSS'), (63, 'VSS'), (12, 'VSSA')])]
    p += [('B', 22, 30, 'VCAP', ps), ('B', 30, 62, 'VCAP', ps)]
    right = {2: (20, 'PA4'), 3: (24, 'PC4'), 4: (21, 'PA5/SPI1_SCK'), 5: (23, 'PA7/SPI1_MOSI'), 6: (22, 'PA6/SPI1_MISO'), 7: (25, 'PC5'), 8: (26, 'PB0'),
             11: (33, 'PB12'), 12: (34, 'PB13/SPI2_SCK'), 13: (36, 'PB15/SPI2_MOSI'), 14: (35, 'PB14/SPI2_MISO'),
             17: (14, 'PA0/UART4_TX'), 18: (61, 'PB8/UART4_RX'),
             21: (54, 'PD2'), 22: (51, 'PC10/SPI3_SCK'), 23: (53, 'PC12/SPI3_MOSI'), 24: (52, 'PC11/SPI3_MISO'),
             27: (37, 'PC6/TIM3_CH1'), 28: (38, 'PC7/TIM3_CH2'), 29: (39, 'PC8/TIM3_CH3'), 30: (40, 'PC9/TIM3_CH4')}
    left = {2: (45, 'PA12/USB_DP'), 3: (44, 'PA11/USB_DM'), 4: (42, 'PA9'), 6: (8, 'PC0/ADC1_IN10'), 7: (9, 'PC1/ADC1_IN11'), 8: (10, 'PC2/ADC1_IN12'),
            10: (11, 'PC3'), 11: (15, 'PA1'), 15: (46, 'PA13/SWDIO'), 16: (49, 'PA14/SWCLK'), 17: (55, 'PB3/SWO'), 18: (7, 'NRST'),
            24: (60, 'BOOT0'), 28: (27, 'PB1'), 30: (41, 'PA8/TIM1_CH1')}
    p += [('R', k, n, nm, b) for k, (n, nm) in right.items()]
    p += [('L', k, n, nm, 'input' if nm in ('NRST', 'BOOT0') else b) for k, (n, nm) in left.items()]
    spare = [(2, 'PC13'), (3, 'PC14'), (4, 'PC15'), (5, 'PH0'), (6, 'PH1'), (16, 'PA2'), (17, 'PA3'), (28, 'PB2'),
             (29, 'PB10'), (43, 'PA10'), (50, 'PA15'), (56, 'PB4'), (57, 'PB5'), (58, 'PB6'), (59, 'PB7')]
    p += [('L' if i < 8 else 'R', 33 + i % 8, n, nm, b) for i, (n, nm) in enumerate(spare)]
    return ic('STM32H562RGT6', 41, 42, p, 'Arm Cortex-M33 microcontroller, 250 MHz, 1 MB flash, LQFP-64', sheet='https://www.st.com/resource/en/datasheet/stm32h562rg.pdf')


def arming():
    """KiCad's two-way switch drawing with the Omron D2F pin numbers: 1 COM, 2 NO, 3 NC."""
    raw = find_block(open(KSYM + '/Switch.kicad_sym').read(), 'SW_SPDT').replace('"SW_SPDT', '"Arming_switch')
    new = {'1': ('3', 'NC'), '2': ('1', 'COM'), '3': ('2', 'NO')}
    out, i = [], 0
    for m in re.finditer(r'\(pin \w+ \w+.*?\(name "(\w+)".*?\(number "(\d)"', raw, re.S):
        nn, nm = new[m.group(2)]
        t = re.sub(r'\(name "\w+"', '(name "%s"' % nm, m.group(0)); t = re.sub(r'\(number "\d"$', '(number "%s"' % nn, t)
        out += [raw[i:m.start()], t]; i = m.end()
    return ''.join(out) + raw[i:]


def build(path):
    b, o, i, pw, ps = 'bidirectional', 'output', 'input', 'power_in', 'passive'
    s = [mcu(), arming()]
    s.append(ic('TPS62933', 9, 10, [('L', 2, 3, 'VIN', pw), ('L', 4, 2, 'EN', i), ('L', 5, 1, 'RT', ps), ('L', 7, 7, 'SS', ps),
             ('R', 2, 6, 'BST', ps), ('R', 4, 5, 'SW', o), ('R', 7, 8, 'FB', i), ('B', 5, 4, 'GND', pw)], '3 A step-down converter, 3.8 to 30 V in'))
    s.append(ic('BMI088', 13, 13, [('L', 2, 14, '~{CSB1}/ACC', i), ('L', 3, 5, '~{CSB2}/GYR', i), ('L', 4, 8, 'SCK', i), ('L', 5, 9, 'SDI', b),
             ('L', 6, 15, 'SDO1', 'tri_state'), ('L', 7, 10, 'SDO2', 'tri_state'), ('L', 9, 16, 'INT1', b), ('L', 10, 12, 'INT3', b),
             ('R', 9, 1, 'INT2', b), ('R', 10, 13, 'INT4', b), ('T', 8, 3, 'VDD', pw), ('T', 11, 11, 'VDDIO', pw),
             ('B', 3, 7, 'PS', i), ('B', 5, '4 2', 'GNDA', pw), ('B', 8, 6, 'GNDIO', pw)], '3-axis accelerometer and 3-axis gyroscope'))
    s.append(ic('BMP384', 9, 8, [('L', 2, 6, '~{CSB}', i), ('L', 3, 2, 'SCK', i), ('L', 4, 4, 'SDI', b), ('L', 5, 5, 'SDO', b), ('R', 5, 7, 'INT', o),
             ('T', 4, 10, 'VDD', pw), ('T', 7, 1, 'VDDIO', pw), ('B', 4, '3 8 9', 'VSS', pw)], 'Gel-filled barometric pressure sensor'))
    s.append(ic('SAM-M10Q', 15, 10, [('L', 2, 14, 'RXD', i), ('L', 3, 13, 'TXD', o), ('L', 5, 18, '~{RESET}', i), ('L', 6, 8, '~{SAFEBOOT}', i),
             ('R', 2, 7, 'TIMEPULSE', o), ('R', 3, 19, 'EXTINT', i), ('R', 5, 9, 'SDA', b), ('R', 6, 12, 'SCL', i), ('R', 8, 3, 'V_BCKP', ps),
             ('T', 4, 17, 'VCC', pw), ('T', 8, 2, 'V_IO', pw), ('B', 6, '1 4 5 6 10 11 15 16 20', 'GND', pw)], 'GPS receiver with its own antenna'))
    s.append(ic('W25Q128JVS', 10, 8, [('L', 2, 1, '~{CS}', i), ('L', 3, 6, 'CLK', i), ('L', 4, 5, 'DI', b), ('L', 5, 2, 'DO', b),
             ('R', 3, 3, '~{WP}', i), ('R', 5, 7, '~{HOLD}', i), ('T', 5, 8, 'VCC', pw), ('B', 5, 4, 'GND', pw)], '16 MB flash memory for the flight log'))
    s.append(ic('USBLC6-2SC6', 8, 6, [('L', 2, 1, 'I/O1', ps), ('L', 4, 3, 'I/O2', ps), ('R', 2, 6, 'I/O1', ps), ('R', 4, 4, 'I/O2', ps),
             ('T', 4, 5, 'VBUS', ps), ('B', 4, 2, 'GND', ps)], 'Static protection for USB'))
    # every contact is drawn, so it is plain that the plug fits both ways up: A contacts one way, B contacts the other
    s.append(ic('USB_C', 9, 20, [('R', 2, 'A4', 'VBUS', ps), ('R', 3, 'A9', 'VBUS', ps), ('R', 4, 'B4', 'VBUS', ps), ('R', 5, 'B9', 'VBUS', ps),
             ('R', 7, 'A5', 'CC1', b), ('R', 8, 'B5', 'CC2', b), ('R', 14, 'A7', 'D-', b), ('R', 15, 'B7', 'D-', b), ('R', 17, 'A6', 'D+', b), ('R', 18, 'B6', 'D+', b),
             ('L', 7, 'A8', 'SBU1', b), ('L', 8, 'B8', 'SBU2', b), ('B', 2, 'SH', 'SHIELD', ps),
             ('B', 4, 'A1', 'GND', ps), ('B', 5, 'A12', 'GND', ps), ('B', 6, 'B1', 'GND', ps), ('B', 7, 'B12', 'GND', ps)], 'USB-C socket, 16 contacts, works both ways up', ref='J', vlen=2 * G))
    s.append(ic('TPS2121', 10, 12, [('L', 2, 7, 'IN1', pw), ('L', 5, 2, 'IN2', pw), ('L', 8, 6, 'PR1', i), ('L', 9, 3, 'CP2', i), ('L', 10, 5, 'OV1', i), ('L', 11, 4, 'OV2', i),
             ('R', 2, 1, 'OUT', 'power_out'), ('R', 3, 8, 'OUT', ps), ('R', 5, 9, 'ST', ps), ('R', 8, 11, 'SS', ps), ('R', 10, 10, 'ILM', ps), ('B', 5, 12, 'GND', pw)],
             'Power chooser: joins two supplies and blocks current flowing back', sheet='https://www.ti.com/lit/ds/symlink/tps2121.pdf'))
    s.append(ic('AP2112K-3.3', 7, 6, [('L', 2, 1, 'VIN', pw), ('L', 4, 3, 'EN', i), ('R', 2, 5, 'VOUT', 'power_out'), ('R', 4, 4, 'NC', 'no_connect'), ('B', 3, 2, 'GND', pw)],
             '3.3 V regulator, 600 mA, 6 V at most in'))
    gates = [(3, 1, 2, 3), (14, 4, 5, 6), (25, 10, 9, 8), (36, 13, 12, 11)]
    s.append(ic('74HCT125', 8, 39, [('L', k, a, '%dA' % (n + 1), i) for n, (k, e, a, y) in enumerate(gates)] + [('R', k, y, '%dY' % (n + 1), o) for n, (k, e, a, y) in enumerate(gates)]
             + [('B', 2 + n, e, '~{%dOE}' % (n + 1), i) for n, (k, e, a, y) in enumerate(gates)] + [('T', 4, 14, 'VCC', pw), ('B', 6, 7, 'GND', pw)],
             'Four buffers that turn 3.3 V signals into 5 V ones'))
    s.append(ic('Battery_XT30', 6, 6, [('R', 2, 2, '+', ps), ('R', 4, 1, '-', ps)], 'XT30 battery plug', ref='J'))
    s.append(ic('Servo_plug', 7, 4, [('L', 2, 1, 'SIG', ps), ('R', 1, 2, '+', ps), ('R', 3, 3, '-', ps)], 'Servo plug: signal, battery +, ground', ref='J'))
    s.append(ic('Igniter_terminal', 6, 6, [('L', 2, 1, 'A', ps), ('L', 4, 2, 'B', ps)], 'Screw terminal for the landing motor igniter', ref='J'))
    s.append(ic('TC2030', 8, 7, [('T', 4, 1, 'VCC', ps), ('R', 2, 2, 'SWDIO', b), ('R', 3, 4, 'SWCLK', ps), ('R', 4, 6, 'SWO', ps), ('R', 5, 3, '~{RESET}', ps),
             ('B', 4, 5, 'GND', ps)], 'Tag-Connect programming pads (no part fitted)', ref='J'))
    s.append(ic('Buzzer', 5, 5, [('L', 1, 2, '+', ps), ('L', 4, 3, '-', ps), ('R', 1, 1, 'NC', 'no_connect')], 'Magnetic buzzer, 3 V, 4 kHz', ref='BZ'))
    open(path, 'w').write('(kicad_symbol_lib (version 20241209) (generator "fc-gen") (generator_version "10.0")\n' + '\n'.join(s) + '\n)\n')


if __name__ == '__main__':
    import sys
    build(sys.argv[1])
