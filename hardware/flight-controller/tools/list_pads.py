"""Lists every pad for route.py: KPY list_pads.py BOARD.kicad_pcb PADS.json"""
import pcbnew,sys,json
b=pcbnew.LoadBoard(sys.argv[1]); f=lambda v:round(v/1e6-100,3); o=[]
for p in b.GetPads():
    r=p.GetParentFootprint().GetReference(); bb=p.GetBoundingBox(); o.append((r,p.GetNumber(),p.GetNetname(),f(p.GetPosition().x),f(p.GetPosition().y),f(bb.GetLeft()),f(bb.GetTop()),f(bb.GetRight()),f(bb.GetBottom()),''.join(k for k,l in(('F',pcbnew.F_Cu),('B',pcbnew.B_Cu)) if p.IsOnLayer(l)),round(p.GetDrillSize().x/1e6,3)))
json.dump(o,open(sys.argv[2],'w'))
