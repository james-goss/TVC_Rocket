"""Draw the whole schematic and check it: python3 gen.py [REPORT_FOLDER]"""
import json, os, re, subprocess, sys
import sch, symbols, lint, root
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(H)
K = '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
rep = sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, 'reports'); os.makedirs(rep, exist_ok=True)
symbols.build(OUT + '/FC.kicad_sym'); sch.LOCAL_LIBS['FC'] = OUT + '/FC.kicad_sym'
open(OUT + '/sym-lib-table', 'w').write('(sym_lib_table (version 7)\n  (lib (name "FC")(type "KiCad")(uri "${KIPRJMOD}/FC.kicad_sym")(options "")(descr "Flight controller parts"))\n)\n')
open(OUT + '/fp-lib-table', 'w').write('(fp_lib_table (version 7)\n  (lib (name "FC")(type "KiCad")(uri "${KIPRJMOD}/FC.pretty")(options "")(descr "Flight controller footprints"))\n)\n')
pro = OUT + '/flight-controller.kicad_pro'
if not os.path.exists(pro):
    json.dump({'meta': {'filename': 'flight-controller.kicad_pro', 'version': 3}, 'schematic': {'legacy_lib_dir': '', 'legacy_lib_list': []}, 'sheets': [], 'text_variables': {}}, open(pro, 'w'), indent=2)
r, subs = root.build()
r.write(OUT + '/flight-controller.kicad_sch', [('/' + r.uuid, lambda x: x)])
for s, path in subs: s.write(os.path.join(OUT, s.file), [(path, lambda x: x)])
top = OUT + '/flight-controller.kicad_sch'
subprocess.run([K, 'sch', 'export', 'svg', top, '-o', rep + '/svg', '-e'], capture_output=True)
subprocess.run([K, 'sch', 'export', 'pdf', top, '-o', rep + '/schematic.pdf'], capture_output=True)
subprocess.run([K, 'sch', 'erc', top, '-o', rep + '/erc.txt', '--severity-all'], capture_output=True)
subprocess.run([K, 'sch', 'export', 'netlist', top, '-o', rep + '/netlist.net'], capture_output=True)
names = {'USB': 'usb', 'Power': 'power', 'Landing motor igniter': 'igniter', 'Computer': 'computer', 'Sensors and flight log': 'sensors', 'Servos': 'servos'}
for f in sorted(os.listdir(rep + '/svg')):
    n = f[:-4].replace('flight-controller-', '')
    p = lint.lint(os.path.join(OUT, names.get(n, 'flight-controller') + '.kicad_sch'), rep + '/svg/' + f)
    print('%-26s' % n, '; '.join(p) or 'layout clean')
t = re.split(r'\n(?=\[)', open(rep + '/erc.txt').read())
print('Electrical check:', '\n'.join(x for x in t[1:] if not re.match(r'\[(footprint_link|lib_symbol)', x)) or 'clean')
