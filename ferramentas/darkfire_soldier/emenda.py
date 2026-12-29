# confere no .glb se o fogo aceso fecha nas emendas (cada clipe comeca e acaba igual ao quadro 0 do Idle, a Defense acaba igual ao Defense_Idle) e se em todo quadro cada emissor tem chama acesa. uso: python emenda.py arq.glb
import json,struct,sys,numpy as np
b=open(sys.argv[1],'rb').read();n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);B=b[28+n:];A=g['accessors'];N=g['nodes']
def ac(i):a=A[i];v=g['bufferViews'][a['bufferView']];k={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(B,'f4',a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
P={};ruim=0
for a in g['animations']:
    D={}
    for c in a['channels']:
        nm=N[c['target']['node']]['name']
        if nm.startswith(('fx_vivo','fx_emi')):s=a['samplers'][c['sampler']];D[nm,c['target']['path']]=(ac(s['input'])[:,0],ac(s['output']))
    P[a['name']]={k:(v[1][0],v[1][-1]) for k,v in D.items()};Q=round(max(v[0][-1] for v in D.values())*30);T=np.arange(Q+1)/30;mn=99
    for e in sorted({k[0] for k in D if k[0].startswith('fx_emi')}):
        on=sum((np.interp(T,*[D[k][0],D[k][1][:,0]])>.5).astype(int) for k in D if k[0].startswith('fx_vivo'+e[6:]+'_'));mn=min(mn,int(on.min()));ruim+=on.min()<1
    print('FOGO',a['name'],'quadros de chama acesos por emissor: minimo',mn)
def dif(a,i,c,j):
    m=0
    for k in P[a]:
        x,y=P[a][k][i],P[c][k][j]
        if k[1]=='rotation' and x@y<0:y=-y
        m=max(m,float(abs(x-y).max()))
    return round(m,5)
r=[('Idle',1,'Idle',0),('Defense_Idle',1,'Defense_Idle',0),('Defense',1,'Defense_Idle',0),('Summon',1,'Idle',0)]+[(k,0,'Idle',0) for k in('Attack','Damage','Defense','Destroy')]+[(k,1,'Idle',0) for k in('Attack','Damage')]
d={f"{a}{'if'[i]}-{c}{'if'[j]}":dif(a,i,c,j) for a,i,c,j in r};print('EMENDAS do fogo',d);ruim+=max(d.values())>.004;sys.exit(1 if ruim else 0)
