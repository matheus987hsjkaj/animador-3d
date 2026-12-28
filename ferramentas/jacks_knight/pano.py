# maior giro entre quadros vizinhos dos ossos de pano e cabelo, lido no .glb: python pano.py arquivo.glb
import sys,json,struct,numpy as np
b=open(sys.argv[1],'rb').read();n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);B=b[28+n:];A=g['accessors'];N=g['nodes']
def ac(i):a=A[i];v=g['bufferViews'][a['bufferView']];k={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(B,'f4',a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
for a in g['animations']:
    r=[]
    for c in a['channels']:
        nm=N[c['target']['node']]['name']
        if c['target']['path']=='rotation' and nm.startswith(('Saia','Hair','Mecha')):
            q=ac(a['samplers'][c['sampler']]['output']);d=np.degrees(2*np.arccos(np.clip(abs((q[1:]*q[:-1]).sum(1)),0,1)))
            if len(d):r.append((round(float(d.max()),1),nm,int(d.argmax())+1))
    print('PANO',a['name'],sorted(r,reverse=True)[:4])
