"""Turns pads and copper.py into the router's input, runs it, adds ground stitching, writes tracks.json.

    python3 route.py PADS.json ROUTER OUT.json
"""
import json, sys, subprocess, math, collections, os
import copper as c
pads = json.load(open(sys.argv[1])); nets = sorted({p[2] for p in pads if p[2] and not p[2].startswith('unconnected')}); idx = {n: i for i, n in enumerate(nets)}
W = {'/Power/USB_5V': (.5, .2), '+5V': (.3, .15), '/Power/5V_BATTERY': (.25, .15), 'GND': (.2, .15), '+3V3': (.25, .15), '/VBAT': (.3, .15), 'Net-(U1-BST)': (.25, .15), 'Net-(BZ1--)': (.3, .15),
     'Net-(J3-SIG)': (.2, .15), 'Net-(J4-SIG)': (.2, .15), 'Net-(J5-SIG)': (.2, .15), 'Net-(J6-SIG)': (.2, .15), 'Net-(J7-A)': (.2, .2), 'Net-(J7-B)': (.2, .2), 'Net-(SW1-NC)': (.2, .2), 'Net-(Q5-G)': (.2, .15)}
PLANE = {'+3V3': 1, '/VBAT': 1, 'GND': 2}
DONE = {n for n, _, _ in c.LINES} | {'Net-(U1-SW)', 'Net-(J1-+)', 'Net-(Q2-S)'}


def inside(p, x, y):
    r = False; j = len(p) - 1
    for i in range(len(p)):
        if (p[i][1] > y) != (p[j][1] > y) and x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]: r = not r
        j = i
    return r


o = []
for n in nets: w, cl = W.get(n, (.15, .15)); o.append('net %s %g %g .25 %d' % (n.replace(' ', '_'), w, cl, PLANE.get(n, 0)))
lay = lambda s: (1 if 'F' in s else 0) | (2 if 'B' in s else 0)
for p in pads:
    ref, num, net, x, y, x1, y1, x2, y2, l, drill = p
    o.append('pad %d %g %g %g %g %g %g %d %d' % (idx.get(net, -1), x, y, x1, y1, x2, y2, 3 if drill else lay(l), drill > 0))
groups = collections.defaultdict(list)
for i, p in enumerate(pads):
    n = p[2]
    if n not in idx or n in DONE: continue
    if n in PLANE and (p[10] or p[9] == 'FB'): continue                      # through pins meet their plane directly
    zi = next((k for k, (zn, pts) in enumerate(c.TOP) if zn == n and inside(pts, p[3], p[4]) and not p[10] or zn == n and p[10] and inside(pts, p[3], p[4])), None)
    if n in PLANE and zi is not None: continue                                # has its own vias
    groups[n, ('z', zi) if zi is not None else (p[3], p[4])].append(i)
for (n, _), v in groups.items(): o.append('group %d %s' % (idx[n], ' '.join(map(str, v))))
for n, w, p in c.LINES:
    for a, b in zip(p, p[1:]): o.append('seg %d 0 %g %g %g %g %g' % (idx[n], *a, *b, w))
for n, x, y in c.VIAS: o.append('via %d %g %g .25' % (idx[n], x, y))
P = lambda pts: ' '.join('%g %g' % q for q in pts)
o.append('region block %d 5 0 %s' % (idx['GND'], P(c.GPS_IN))); o.append('region block -1 5 0 %s' % P(c.IMU_IN))
for q in c.POSTS: o.append('region block -1 6 0 ' + P(q))
for q in c.HEADS: o.append('region block -1 7 0 ' + P(q))
o.append('region soft -1 2 .6 ' + P([(-8, -8), (8, -8), (8, 8), (-8, 8)]))
o.append('region soft %d 2 .7 %s' % (idx['/VBAT'], P(c.VBAT_PLANE))); o.append('region plane %d 0 0 %s' % (idx['/VBAT'], P(c.VBAT_PLANE)))
for n, pts in c.TOP: o.append('region soft %d 1 6 %s' % (idx[n], P(pts)))
o.append('region soft -1 1 14 ' + P(c.NOISY)); o.append('region soft -1 2 3 ' + P(c.NOISY))
o.append('iters %s' % os.environ.get('ITERS', '60'))
r = subprocess.run([sys.argv[2]], input='\n'.join(o), capture_output=True, text=True); print('\n'.join(r.stderr.strip().split('\n')[-int(os.environ.get('TAIL', '6')):]))
name = {n.replace(' ', '_'): n for n in nets}; T = {'seg': [], 'via': []}
for l in r.stdout.split('\n'):
    f = l.split()
    if f and f[0] == 'seg': T['seg'].append([name[f[1]], int(f[2])] + [float(v) for v in f[3:]])
    if f and f[0] == 'via': T['via'].append([name[f[1]]] + [float(v) for v in f[2:]])
# ground stitching: a via wherever there is free room, about every 3 mm
segs = [(s[0], s[1], *s[2:6], s[6] / 2) for s in T['seg']] + [(n, 0, *a, *b, w / 2) for n, w, p in c.LINES for a, b in zip(p, p[1:])]
vias = [(v[0], v[1], v[2]) for v in T['via']] + list(c.VIAS)
def ds(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1; l = dx * dx + dy * dy; t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / l)) if l else 0
    return math.hypot(px - x1 - t * dx, py - y1 - t * dy)
KEEP = [[(cx + (px - cx) * 1.15, cy + (py - cy) * 1.15) for px, py in q] for q in c.POSTS + c.HEADS for cx, cy in [(sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q))]]
def free(x, y):
    if math.hypot(x, y) > 35.2 or y < -34.5: return False
    if any(inside(q, x, y) for q in KEEP + [c.IMU_IN] + [[(-10, -36), (10, -36), (10, -28.4), (-10, -28.4)]]): return False
    if any(n != 'GND' and (inside(q, x, y) or min(ds(x, y, *a, *b) for a, b in zip(q, q[1:] + q[:1])) < .5) for n, q in c.TOP): return False
    for p in pads:
        d = math.hypot(max(p[5] - x, 0, x - p[7]), max(p[6] - y, 0, y - p[8]))
        if d < (.3 if p[2] == 'GND' else .47): return False
    for n, _, x1, y1, x2, y2, h in segs:
        if ds(x, y, x1, y1, x2, y2) < (.25 if n == 'GND' else h + .25 + .2): return False
    return all(math.hypot(x - v[1], y - v[2]) > (.8 if v[0] == 'GND' else .72) for v in vias)
added = 0; near = [(x, y) for n, x, y in vias if n == 'GND']
for j in range(-28, 29):
    for i in range(-28, 29):
        x, y = i * 1.25, j * 1.25
        if any(math.hypot(x - a, y - b2) < 2.9 for a, b2 in near): continue
        for dx, dy in ((0, 0), (.4, 0), (-.4, 0), (0, .4), (0, -.4)):
            if free(x + dx, y + dy): near.append((x + dx, y + dy)); vias.append(('GND', x + dx, y + dy)); T['via'].append(['GND', round(x + dx, 3), round(y + dy, 3), .5]); added += 1; break
print(len(T['seg']), 'tracks', len(T['via']), 'vias,', added, 'of them ground stitching')
json.dump(T, open(sys.argv[3], 'w'))
