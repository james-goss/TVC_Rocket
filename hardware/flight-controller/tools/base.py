"""Sheet helper: place parts by reference, draw wires, add junctions automatically."""
import re, uuid
import sch
from sch import Sheet
from parts import P

G = 2.54
_NS = uuid.UUID('0d6c3f0e-52a5-4d0c-9a53-7f2f6a1b9c21')
_ctr = [0]


def U():
    _ctr[0] += 1
    return str(uuid.uuid5(_NS, 'fc-%d' % _ctr[0]))


sch.U = U


class S(Sheet):
    """Sheet with part placement by reference, wire tracking and automatic junctions."""
    

    def __init__(self, title, file, paper='A4', comments=()):
        Sheet.__init__(self, title, paper=paper, rev='A', date='2026-12-25', comments=comments)
        self.file = file
        self.segs = []
        self.parts = {}
        self.anchors = []      # label / sheet-pin points that must split wires

    def part(self, ref, at, rot=0, mirror=False, refpos=None, valpos=None, justify=None, **kw):
        d = P[ref]
        x, y = at
        if d['sym'].startswith('FC:') and refpos is None and ref != 'SW1':
            refpos, valpos, justify = (x, round(y - 3.81, 4)), (x, round(y - 1.27, 4)), 'left'
        p = self.place(d['sym'], ref, d['value'], at, rot=rot, mirror=mirror, fp=d['fp'], lcsc=d['lcsc'], mpn=d['mpn'],
                       refpos=refpos, valpos=valpos, justify=justify, in_bom=d['bom'], **kw)
        p.uuid = str(uuid.uuid5(_NS, ref))
        self.parts[(ref, 1)] = p
        return p

    def notes(self, lines, at=None):
        x, y = at or (17.78, {'A4': 172.72, 'A3': 256.54}.get(self.paper, 172.72))
        self.text('Notes', (x, y), 1.524, bold=True)
        for i, l in enumerate(lines):
            self.text('%d. %s' % (i + 1, l), (x, y + 4.445 + i * 3.81))

    def P(self, ref, pin, unit=None):
        if unit is None:
            for (r, u), p in self.parts.items():
                if r == ref:
                    try:
                        return p.pin(pin)
                    except KeyError:
                        pass
            raise KeyError('%s.%s' % (ref, pin))
        return self.parts[(ref, unit)].pin(pin)

    def wire(self, *pts):
        pts = [(round(x, 4), round(y, 4)) for x, y in pts]
        for a, b in zip(pts, pts[1:]):
            if a != b:
                self.segs.append((a, b))

    # rails and ground
    def rail(self, name, pt, rot=0):
        if name == 'GND':
            return self.power('GND', pt, rot)
        return self.power(name, pt, rot, lib='power')

    # power-symbol references numbered across the whole design, not per sheet
    _count = {'pwr': 0, 'flg': 0}

    def power(self, name, at, rot=0, lib='power'):
        S._count['pwr'] += 1
        kw = {}
        if name == 'GND' and rot in (90, 270):   # sideways ground: keep the text clear of the symbol
            d = 5.08 if rot == 90 else -5.08
            kw = dict(refpos=at, valpos=(round(at[0] + d, 4), at[1]))
        return self.place('%s:%s' % (lib, name), '#PWR%03d' % S._count['pwr'], name, at, rot, **kw)

    def flag(self, at, rot=0, valpos=None, hide_val=True):
        S._count['flg'] += 1
        if valpos is None:
            valpos = (at[0], at[1] + (3.81 if rot == 180 else -3.81))
        return self.place('power:PWR_FLAG', '#FLG%03d' % S._count['flg'], 'PWR_FLAG', at, rot, valpos=valpos, hide_val=hide_val)

    def gnd(self, pt):
        return self.power('GND', pt, 0)

    def nc(self, pt):
        self.noconn(pt)

    def hl(self, name, pt, shape='input', side='left'):
        """Hierarchical label; side='left' puts the label text left of pt."""
        self.anchors.append(pt)
        self.hlabel(name, pt, shape=shape, rot=180 if side == 'left' else 0)

    def lbl(self, name, pt, rot=0):
        self.anchors.append(pt)
        self.label(name, pt, rot)

    # vertical 2-pin part with pin 1 at top point
    def vpart(self, ref, x, ytop, **kw):
        return self.part(ref, (x, round(ytop + 3.81, 4)), **kw)

    # horizontal 2-pin part with pin 1 at left point (R/C/L rotated)
    def hpart(self, ref, xleft, y, **kw):
        kw.setdefault('refpos', (round(xleft + 3.81, 4), round(y - 2.54, 4)))
        kw.setdefault('valpos', (round(xleft + 3.81, 4), round(y + 2.54, 4)))
        return self.part(ref, (round(xleft + 3.81, 4), y), rot=90, **kw)

    def decap(self, ref, x, yrail, gap=0, top_rail=None):
        """Vertical cap hanging below a horizontal rail at yrail, GND below."""
        ytop = yrail + gap
        self.vpart(ref, x, ytop)
        if gap:
            self.wire((x, yrail), (x, ytop))
        self.gnd((x, ytop + 7.62))
        if top_rail:
            self.rail(top_rail, (x, yrail))

    def pinpts(self):
        pins = []
        for p, props, pnums, *_ in self.symbols:
            seen = set()
            for pp in p.ls.pins:
                if pp['unit'] in (0, p.unit) and not pp['hidden']:
                    pt = p.pin(pp['num'])
                    pt = (round(pt[0], 4), round(pt[1], 4))
                    if pt not in seen:
                        seen.add(pt); pins.append(pt)
        return pins

    def split(self):
        pts = set(self.pinpts()) | set(self.anchors)
        for a, b in self.segs:
            pts.add(a); pts.add(b)
        out = []
        for a, b in self.segs:
            inner = []
            for pt in pts:
                if a[0] == b[0] == pt[0] and min(a[1], b[1]) < pt[1] < max(a[1], b[1]):
                    inner.append(pt)
                elif a[1] == b[1] == pt[1] and min(a[0], b[0]) < pt[0] < max(a[0], b[0]):
                    inner.append(pt)
            chain = [a] + sorted(inner, key=lambda p: abs(p[0] - a[0]) + abs(p[1] - a[1])) + [b]
            out += list(zip(chain, chain[1:]))
        # drop duplicates
        seen = set(); self.segs = []
        for a, b in out:
            k = tuple(sorted((a, b)))
            if k not in seen:
                seen.add(k); self.segs.append((a, b))

    def junctions(self):
        pins = self.pinpts()
        cnt = {}
        def add(pt, n):
            cnt[pt] = cnt.get(pt, 0) + n
        for a, b in self.segs:
            add(a, 1); add(b, 1)
        for pt in pins:
            add((round(pt[0], 4), round(pt[1], 4)), 1)
        for pt in list(cnt):
            for a, b in self.segs:
                if pt in (a, b):
                    continue
                if a[0] == b[0] == pt[0] and min(a[1], b[1]) < pt[1] < max(a[1], b[1]):
                    add(pt, 2)
                elif a[1] == b[1] == pt[1] and min(a[0], b[0]) < pt[0] < max(a[0], b[0]):
                    add(pt, 2)
        for pt, n in cnt.items():
            if n >= 3:
                self.junction(pt)

    def finish(self):
        self.split()
        self.junctions()
        for a, b in self.segs:
            Sheet.wire(self, a, b)
