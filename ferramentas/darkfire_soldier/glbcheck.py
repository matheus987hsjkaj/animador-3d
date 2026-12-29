# confere o .glb exportado, direto nos bytes
import json,struct,sys,numpy as np
b=open(sys.argv[1],'rb').read();n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);B=b[28+n:];A=g['accessors'];N=g['nodes']
def ac(i):
    a=A[i];v=g['bufferViews'][a['bufferView']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];d={5126:'f4',5125:'u4',5123:'u2',5121:'u1'}[a['componentType']];return np.frombuffer(B,d,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],k)
J=g['skins'][0]['joints'];print('MB',round(len(b)/1e6,2),'juntas',len(J),'fx',sum(N[j]['name'].startswith('fx_') for j in J),'skins',len(g['skins']),'ext',g.get('extensionsUsed'),'materiais',len(g['materials']))
print('imagens',[(i.get('name'),i['mimeType'],round(g['bufferViews'][i['bufferView']]['byteLength']/1e3)) for i in g['images']])
for m in g['meshes']:
    for p in m['primitives']:
        w=ac(p['attributes']['WEIGHTS_0']).astype(float);w=w/255 if w.max()>1.5 else w;s=w.sum(1);assert abs(s-1).max()<.01 and 'JOINTS_1' not in p['attributes'];
    print(m['name'],sum(A[p['indices']]['count']//3 for p in m['primitives']),end=' | ')
print()
for a in g['animations']:
    ch={(N[c['target']['node']]['name'],c['target']['path']):a['samplers'][c['sampler']] for c in a['channels']};falta=[(N[j]['name'],p) for j in J for p in('translation','rotation','scale') if (N[j]['name'],p) not in ch and not (N[j]['name'].startswith('fx_vivo') and p!='scale')]
    ruim=[]
    for (k,p),s in ch.items():
        if k.startswith('fx_') and not k.startswith(('fx_vivo','fx_emi')) and p=='scale':
            v=ac(s['output']);lim=.0011 if k=='fx_shield' else .00011
            if k=='fx_shield' and a['name'].startswith('Defense'):continue
            if abs(v[0]).max()>lim or abs(v[-1]).max()>lim:ruim.append(k)
            if k=='fx_flauta' and a['name']!='Flute':assert abs(v).max()<lim
            if k=='fx_shield':assert abs(v).max()<lim
    t=max(ac(s['input'])[-1,0] for s in ch.values());print(a['name'],round(float(t),3),'s','canais que faltam',len(falta),'efeito aceso na ponta',ruim)
