"""Builds flight-controller.kicad_pcb: outline, parts, nets, copper areas and lettering. Run with KiCad's own python.

    python3 board.py NETLIST.net OUT.kicad_pcb [TRACKS.json]
"""
import sys, os, json, math, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pcbnew
import netparse, parts, placement as pl
LIB = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'
MM = 1e6
CX, CY = 100.0, 100.0
V = lambda x, y: pcbnew.VECTOR2I(int(round((CX + x) * MM)), int(round((CY + y) * MM)))
mm = lambda v: int(round(v * MM))
F, B, I1, I2, EDGE, SILK, BSILK = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.Edge_Cuts, pcbnew.F_SilkS, pcbnew.B_SilkS


def paths(net):
    """ref -> (sheet uuid path, symbol uuid)"""
    t = open(net).read(); out = {}
    for b in re.split(r'\n\t\t\(comp\n', t[t.index('(components'):t.index('(libparts')])[1:]:
        ref = re.search(r'\(ref "([^"]*)"', b)[1]
        sh = re.search(r'\(sheetpath\s+\(names "([^"]*)"\)\s+\(tstamps "([^"]*)"', b); ts = re.findall(r'\n\t\t\t\(tstamps "([^"]*)"', b)
        out[ref] = (sh[1], sh[2], ts[-1])
    return out


def line(b, layer, p, q, w=0.1):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(layer); s.SetStart(V(*p)); s.SetEnd(V(*q)); s.SetWidth(mm(w)); b.Add(s)


def text(b, s, x, y, size=1.0, layer=SILK, ang=0, thick=None):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x, y)); t.SetLayer(layer); t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(thick or size * .15)); t.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
    if layer == BSILK: t.SetMirrored(True)
    b.Add(t); return t


def lset(layers):
    s = pcbnew.LSET()
    for l in layers: s.AddLayer(l)
    return s


def zone(b, net, layers, pts, prio=0, gap=0.2, minw=0.2, solid=False, name=''):
    z = pcbnew.ZONE(b); z.SetLayerSet(lset(layers))
    z.SetNetCode(b.FindNet(net).GetNetCode()); z.SetAssignedPriority(prio); z.SetLocalClearance(mm(gap)); z.SetMinThickness(mm(minw))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(.2)); z.SetThermalReliefSpokeWidth(mm(.3)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); z.SetZoneName(name)
    o = z.Outline(); o.NewOutline()
    for p in pts: o.Append(V(*p))
    b.Add(z); return z


def keepout(b, layers, pts, tracks=True, vias=True, pour=False, name=''):
    z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetLayerSet(lset(layers)); z.SetDoNotAllowTracks(tracks); z.SetDoNotAllowVias(vias)
    z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetDoNotAllowZoneFills(pour); z.SetZoneName(name)
    o = z.Outline(); o.NewOutline()
    for p in pts: o.Append(V(*p))
    b.Add(z)


def disc(r, flat=None, n=120):
    pts = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return [(x, max(y, flat)) for x, y in pts] if flat is not None else pts


def build(netfile, out, tracks=None):
    comps, nets = netparse.load(netfile); where = paths(netfile)
    desc = {r: (re.search(r'\(description "((?:[^"\\]|\\.)*)"', c) or [0, ''])[1] for c in open(netfile).read().split('(comp\n')[1:] for r in re.findall(r'\(ref "([^"]*)"', c)[:1]}
    b = pcbnew.NewBoard(out); b.SetCopperLayerCount(4)
    ds = b.GetDesignSettings(); ds.SetBoardThickness(mm(1.6))
    ds.m_TrackMinWidth = mm(.13); ds.m_ViasMinSize = mm(.5); ds.m_MinThroughDrill = mm(.3); ds.m_ViasMinAnnularWidth = mm(.1)
    ds.m_CopperEdgeClearance = mm(.3); ds.m_HoleClearance = mm(.2); ds.m_HoleToHoleMin = mm(.25); ds.m_MinClearance = mm(.13)
    ds.m_SolderMaskMinWidth = 0; ds.m_SolderMaskExpansion = mm(.04)
    b.SetLayerName(I1, 'GND'); b.SetLayerName(I2, 'POWER'); b.SetLayerType(I1, pcbnew.LT_POWER); b.SetLayerType(I2, pcbnew.LT_POWER)
    pin = {}
    for i, (n, ps) in enumerate(sorted(nets.items()), 1):
        b.Add(pcbnew.NETINFO_ITEM(b, n, i))
        for p in ps: pin[p] = n
    for ref, p in parts.P.items():
        lib, name = p['fp'].split(':'); fp = pcbnew.FootprintLoad(os.path.join(HERE, '..', 'FC.pretty') if lib == 'FC' else LIB + lib + '.pretty', name)
        ours = '%s.step' % name
        if os.path.exists(os.path.join(HERE, '..', 'FC.3dshapes', ours)):   # 3D shapes KiCad does not come with
            m = pcbnew.FP_3DMODEL(); m.m_Filename = '${KIPRJMOD}/FC.3dshapes/' + ours; fp.Models().clear(); fp.Models().push_back(m)
        fp.SetFPID(pcbnew.LIB_ID(lib, name)); fp.SetReference(ref); fp.SetValue(p['value'])
        x, y, a, *side = pl.PLACE[ref]
        b.Add(fp); fp.SetPosition(V(x, y))
        if side: fp.Flip(V(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetOrientationDegrees(a)
        names, sheet, sym = where[ref]; fp.SetPath(pcbnew.KIID_PATH(sheet + sym)); fp.SetSheetname(names); fp.SetSheetfile('')
        if not p['bom']: fp.SetExcludedFromBOM(True)
        for q in fp.Pads():
            n = pin.get((ref, q.GetNumber()))
            if n: q.SetNet(b.FindNet(n))
        for k in ('LCSC', 'MPN'):
            v = comps[ref].get('f:' + k) or comps[ref].get('p:' + k)
            if v: fp.SetField(k, v); fp.GetField(k).SetVisible(False)
        d = desc.get(ref)
        if d: fp.SetLibDescription(d); fp.GetField('Description').SetText(d) if fp.GetField('Description') else None
        fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    # outline: a disc with a flat for the USB socket
    r, yf = pl.R, pl.FLAT; xf = math.sqrt(r * r - yf * yf)
    line(b, EDGE, (-xf, yf), (xf, yf))
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(EDGE); s.SetArcGeometry(V(xf, yf), V(0, r), V(-xf, yf)); s.SetWidth(mm(.1)); b.Add(s)
    import copper; copper.add(sys.modules[__name__], b, tracks)
    b.Save(out); return b


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None)
