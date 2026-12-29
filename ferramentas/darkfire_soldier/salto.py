# efeito que anda enquanto aparece ou some: python salto.py arquivo.glb -> maior distancia entre quadros vizinhos quando so um deles esta visivel
import sys,runpy,io,contextlib,json,struct,numpy as np
b=open(sys.argv[1],'rb').read();n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);B=b[28+n:];A=g['accessors'];N=g['nodes']
def ac(i):a=A[i];v=g['bufferViews'][a['bufferView']];k={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(B,'f4',a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
for a in g['animations']:
    D={}
    for c in a['channels']:
        nm=N[c['target']['node']]['name']
        if nm.startswith('fx_') and not nm.startswith('fx_vivo') and c['target']['path']!='rotation':D.setdefault(nm,{})[c['target']['path']]=(ac(a['samplers'][c['sampler']]['input'])[:,0],ac(a['samplers'][c['sampler']]['output']))
    T=np.arange(round(max(ac(s['input'])[-1,0] for s in a['samplers'])*30)+1)/30;r=[]
    for nm,d in D.items():
        S=np.stack([np.interp(T,d['scale'][0],d['scale'][1][:,i]) for i in range(3)],1).max(1);P=np.stack([np.interp(T,d['translation'][0],d['translation'][1][:,i]) for i in range(3)],1);v=S>.0011;m=v[1:]!=v[:-1]
        if m.any():q=np.linalg.norm(np.diff(P,axis=0),axis=1)*m;r.append((round(float(q.max()),3),nm,int(q.argmax())))
    r.sort(reverse=True);print('SALTO',a['name'],r[:4])
