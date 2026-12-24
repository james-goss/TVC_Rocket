"""Compare our symbols with KiCad's own, and list what each chip pin is wired to: python3 check.py NETLIST"""
import re, sys
from sexp import load, find_block
from netparse import load as nets
import os
H = os.path.dirname(os.path.abspath(__file__)); K = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/'
bad = 0
norm = lambda s: re.sub(r'[~{}_ ]', '', s).upper()
for mine, lib, theirs in (('STM32H562RGT6', 'MCU_ST_STM32H5', 'STM32H562RGTx'), ('BMI088', 'Sensor_Motion', 'BMI088'), ('SAM-M10Q', 'RF_GPS', 'SAM-M8Q'),
                          ('TPS62933', 'Regulator_Switching', 'TPS62933'), ('AP2112K-3.3', 'Regulator_Linear', 'AP2112K-3.3'), ('W25Q128JVS', 'Memory_Flash', 'W25Q128JVS')):
    a = {p['num']: p['name'] for p in load(H + '/../FC.kicad_sym', 'FC', mine).pins}
    raw = open(K + lib + '.kicad_sym').read(); blk = find_block(raw, theirs)
    m = re.search(r'\(extends "([^"]+)"\)', blk)
    if m: blk = find_block(raw, m.group(1))
    b, alt = {}, {}
    for q in re.split(r'\n\s*\(pin ', blk)[1:]:
        n = re.search(r'\(number "([^"]+)"', q).group(1); b[n] = re.search(r'\(name "([^"]*)"', q).group(1); alt[n] = re.findall(r'alternate "([^"]+)"', q)
    miss = set(a) ^ set(b)
    for n in sorted(set(a) & set(b), key=int):
        port, _, func = a[n].partition('/')
        ok = norm(b[n]).startswith(norm(port)) or norm(port) in norm(b[n])
        if mine.startswith('STM32') and func and not func.startswith(('SW',)):
            f = func.replace('ADC1_IN', 'ADC1_INP').replace('USB_DP', 'USB_DP').replace('USB_DM', 'USB_DM')
            if not any(x == f or x.startswith(f) for x in alt[n]): ok = False
        if not ok: print(mine, 'pin', n, 'ours', a[n], 'KiCad', b[n], alt[n][:12]); bad += 1
    print('%-14s %d pins, missing or extra: %s' % (mine, len(a), sorted(miss) or 'none'))
c, n = nets(sys.argv[1])
of = {}
for net, nodes in n.items():
    for r, p in nodes: of.setdefault(r, {})[p] = net
for r in sorted(of, key=lambda r: (r[0], int(re.sub(r'\D', '', r) or 0))):
    if r[0] in 'UQJSBD': print(r, c[r]['value'], ' '.join('%s=%s' % (p, of[r][p].split('/')[-1][:26]) for p in sorted(of[r], key=lambda p: (len(p), p)) if not of[r][p].startswith('unconnected')))
print(len(c), 'parts,', len(n), 'nets')
