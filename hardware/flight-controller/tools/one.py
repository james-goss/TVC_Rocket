"""Draw one sheet on its own and check it: python3 one.py power"""
import os, subprocess, sys
import sch, sheets, symbols, lint
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(H)
K = '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
symbols.build(OUT + '/FC.kicad_sym'); sch.LOCAL_LIBS['FC'] = OUT + '/FC.kicad_sym'
open(OUT + '/sym-lib-table', 'w').write('(sym_lib_table (version 7)\n  (lib (name "FC")(type "KiCad")(uri "${KIPRJMOD}/FC.kicad_sym")(options "")(descr "Flight controller parts"))\n)\n')
s = getattr(sheets, sys.argv[1])(); f = os.path.join(OUT, s.file)
s.write(f, [('/' + s.uuid, lambda r: r)])
subprocess.run([K, 'sch', 'export', 'svg', f, '-o', sys.argv[2], '-e'], capture_output=True)
subprocess.run([K, 'sch', 'export', 'pdf', f, '-o', sys.argv[2] + '/' + sys.argv[1] + '.pdf', '-e'], capture_output=True)
subprocess.run([K, 'sch', 'erc', f, '-o', sys.argv[2] + '/erc.txt', '--severity-all'], capture_output=True)
print('\n'.join(lint.lint(f, sys.argv[2] + '/' + s.file.replace('.kicad_sch', '.svg'))) or 'layout clean')
print(open(sys.argv[2] + '/erc.txt').read()[:3500])
