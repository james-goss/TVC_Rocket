# original CAD meshes -> small binary for the page. Page axes (mm): X = body y, Y = body x - 126, Z = -body z
import json,struct,base64,array
V='/Users/gossy/Desktop/projects/TVC_Rocket/firmware/vehicle/'; v=json.load(open(V+'vehicle.json'))
def glb(n):
    b=open(f'{V}meshes/{n}.glb','rb').read(); m=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+m]); B=b[28+m:]; out=[]
    for node in j['nodes']:
        assert not any(k in node for k in('translation','rotation','scale','matrix')),node
        if 'mesh' not in node: continue
        for p in j['meshes'][node['mesh']]['primitives']:
            def acc(i):
                a=j['accessors'][i]; w=j['bufferViews'][a['bufferView']]; o=w.get('byteOffset',0)+a.get('byteOffset',0); c={'VEC3':3,'SCALAR':1}[a['type']]; f={5126:'f',5125:'I',5123:'H'}[a['componentType']]
                assert w.get('byteStride') in(None,struct.calcsize(f)*c); return struct.unpack_from('<%d%s'%(a['count']*c,f),B,o)
            col=j['materials'][p['material']]['pbrMetallicRoughness']['baseColorFactor'][:3]; out.append((col,acc(p['attributes']['POSITION']),acc(p['indices'])))
    return out
SC=.02; res=[]; tot=0
for n in('airframe','keeper_ring','outer_ring','cartridge','landing_motor','ascent_motor','claw_R','claw_L','leg_1','tvc_rod_yaw','tvc_rod_pitch'):
    L=v['links'][n]; o=L.get('joint_origin') or L.get('origin') or [0,0,0]
    P=[]
    for col,pos,idx in glb(n):
        q=array.array('h'); 
        for i in range(0,len(pos),3): q.extend(round(c/SC*1000) for c in(pos[i+1],pos[i],-pos[i+2]))
        keep=[t for t in range(0,len(idx),3)]; I=array.array('H',idx); tot+=len(idx)//3
        P.append(['#%02x%02x%02x'%tuple(round(255*c) for c in col),base64.b64encode(q.tobytes()).decode(),base64.b64encode(I.tobytes()).decode()])
    res.append(dict(n=n,o=[o[1]*1000,o[0]*1000-126,-o[2]*1000],p=P)); print(n,{k:L[k] for k in L if k not in('parts','inertia')} if n!='airframe' else [k for k in L])
json.dump(dict(s=SC,l=res,legs=[dict(o=[l['hinge_origin'][1]*1000,l['hinge_origin'][0]*1000-126,-l['hinge_origin'][2]*1000],a=[l['hinge_axis'][1],l['hinge_axis'][0],-l['hinge_axis'][2]]) for l in v['legs']['legs']]),open('old.json','w'),separators=(',',':')); print(tot,'triangles')
