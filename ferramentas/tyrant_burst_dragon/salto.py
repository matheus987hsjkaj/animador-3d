# mede no .glb se algum efeito pisca fora do lugar entre dois quadros (jogo a 60 por segundo): python salto.py arquivo.glb
import sys,json,struct,numpy as np
b=open(sys.argv[1],'rb').read();n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);ac=g['accessors']
def dado(i):
    a=ac[i];v=g['bufferViews'][a['bufferView']];k={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(b,'<f4',a['count']*k,28+n+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
nj=[x['name'] for x in g['nodes']];J=g['skins'][0]['joints'];ruim=0;pontas=0
for a in g['animations']:
    N=round(max(dado(s['input']).max() for s in a['samplers'])*30);D={}
    for c in a['channels']:
        s=a['samplers'][c['sampler']];t=np.rint(dado(s['input'])[:,0]*30).astype(int);x=dado(s['output']);k=np.searchsorted(t,np.arange(N+1),side='right')-1;D[nj[c['target']['node']],c['target']['path']]=x[np.clip(k,0,len(x)-1)]
    falta=[nj[j] for j in J if any((nj[j],p) not in D for p in('translation','rotation','scale'))];pior=(0,'')
    for j in J:
        q=nj[j]
        if not q.startswith('fx_') or q.startswith('fx_asa'):continue   # fx_asa anda junto com a asa
        T,S=D[q,'translation']+D['Root','translation'],D[q,'scale'].max(1);v=S>(.0011);d=np.linalg.norm(np.diff(T,axis=0),axis=1)
        if q!='fx_shield' and (v[0] or v[-1]):pontas+=1;print('PONTA visivel',a['name'],q)
        for f in np.where(v[1:]!=v[:-1])[0]:
            if d[f]>1e-4:ruim+=1;print('SALTO escondido/visivel',a['name'],q,f,round(float(d[f]),3))
        for f in np.where(v[1:]&v[:-1]&(np.minimum(S[1:],S[:-1])>.12))[0]:pior=max(pior,(round(float(d[f]),3),q,int(f)))
    print('SALTO',a['name'],N,'canais faltando',falta,'maior passo de efeito aceso',pior)
print('SALTO total',ruim,'pontas acesas',pontas,'| imagens',[(i['mimeType'],g['bufferViews'][i['bufferView']]['byteLength']) for i in g['images']][:4],len(g['images']),'| ext',g.get('extensionsUsed'),'| juntas',len(J))
