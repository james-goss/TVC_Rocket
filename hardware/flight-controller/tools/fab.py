"""Files for ordering from JLCPCB: Gerbers and drill in one zip, parts list and part positions (top side, surface-mount only).

    python3 fab.py            writes ../fab/
"""
import os, sys, csv, subprocess, zipfile, collections, glob, shutil, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import parts
CLI = '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'; PCB = os.path.join(H, '..', 'flight-controller.kicad_pcb'); OUT = os.path.join(H, '..', 'fab'); os.makedirs(OUT, exist_ok=True)
HAND = {'J1': 'Battery plug', 'J3': 'Servo plug', 'J4': 'Servo plug', 'J5': 'Servo plug', 'J6': 'Servo plug', 'J7': 'Igniter terminal', 'SW1': 'Arming switch'}
run = lambda *a: subprocess.run([CLI, 'pcb', 'export', *a], check=True, capture_output=True)
t = tempfile.mkdtemp()
run('gerbers', '-l', 'F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts', '--subtract-soldermask', '-o', t + '/', PCB); run('drill', '--excellon-separate-th', '-o', t + '/', PCB)
with zipfile.ZipFile(os.path.join(OUT, 'gerbers.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
    for f in sorted(glob.glob(t + '/*')): z.write(f, os.path.basename(f))
run('pos', '--format', 'csv', '--units', 'mm', '--side', 'front', '-o', t + '/pos.csv', PCB)
fit = {r for r, p in parts.P.items() if p['bom'] and r not in HAND}
rows = [r for r in csv.DictReader(open(t + '/pos.csv')) if r['Ref'] in fit]; assert {r['Ref'] for r in rows} == fit, fit ^ {r['Ref'] for r in rows}
with open(os.path.join(OUT, 'positions.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation']); [w.writerow([r['Ref'], r['PosX'] + 'mm', r['PosY'] + 'mm', 'Top', '%g' % float(r['Rot'])]) for r in rows]
g = collections.defaultdict(list)
for r, p in parts.P.items():
    if p['bom']: g[p['value'], p['fp'].split(':')[1], p['lcsc'], p['mpn'], r in HAND].append(r)
for hand, name in ((False, 'parts.csv'), (True, 'solder-at-home.csv')):
    with open(os.path.join(OUT, name), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #', 'Maker part', 'Quantity']); [w.writerow([k[0], ','.join(v), k[1], k[2], k[3], len(v)]) for k, v in g.items() if k[4] == hand]
shutil.rmtree(t); print(len(rows), 'parts fitted by the maker,', len(HAND), 'soldered at home;', sorted(os.listdir(OUT)))
