# gera o meta.json do alvo do Attack (mesmo formato do mago/entrega): python alvo.py monstro.glb x,y,z [saida.json] [corpo=SAI,CHEGA,VOLTA,FIM]
# x,y,z = ponto que o ataque acerta dentro do .glb (Y para cima, frente em +Z). O alvo.js leva esse ponto ate o alvo escolhido no app.
# corpo= so para golpe corpo a corpo: quadros em que o monstro sai do lugar, chega ao alvo, comeca a voltar e termina de voltar.
import sys,json,struct,os
import numpy as np
AR=[a for a in sys.argv[1:] if not a.startswith('corpo=')];CP=next((list(map(int,a[6:].split(','))) for a in sys.argv[1:] if a.startswith('corpo=')),None)
glb=AR[0];ALVO=np.array([float(v) for v in AR[1].split(',')]);saida=AR[2] if len(AR)>2 else os.path.join(os.path.dirname(os.path.abspath(glb)),'meta.json')
b=open(glb,'rb').read();n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);N=g['nodes'];VIS=.0011
TIPO={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'};QT={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def dado(i):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];k=QT[a['type']];return np.frombuffer(b,TIPO[a['componentType']],a['count']*k,28+n+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
def gira(q,v):   # quaternios (n,4) em um vetor
    u=q[:,:3];t=2*np.cross(u,v);return v+q[:,3:]*t+np.cross(u,t)
pele=g['skins'][0];J=pele['joints'];IB=dado(pele['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
raiz=next(i for i in J if N[i]['name']=='Root');fx={i:N[i]['name'] for i in N[raiz]['children'] if N[i]['name'].startswith('fx_') and N[i]['name']!='fx_shield'}
at=next((a for a in g['animations'] if a['name']=='Attack'),None)
if not at:sys.exit('FALHOU: o arquivo nao tem Attack')
F=round(max(dado(s['input']).max() for s in at['samplers'])*30);T={}
for c in at['channels']:
    s=at['samplers'][c['sampler']];t=np.rint(dado(s['input'])[:,0]*30).astype(int);x=dado(s['output']);T[c['target']['node'],c['target']['path']]=x[np.clip(np.searchsorted(t,np.arange(F+1),side='right')-1,0,len(x)-1)].astype(float)
if any(np.ptp(T[raiz,p],axis=0).max()>1e-4 for p in('translation','rotation','scale')):sys.exit('FALHOU: o Root anda no Attack; o alvo.js conta com ele parado')
# do espaco do Root (que em alguns monstros nasce virado) para o espaco do modelo
pai={c:i for i,x in enumerate(N) for c in x.get('children',[])};RQ,RP=T[raiz,'rotation'][:1],T[raiz,'translation'][0];i=raiz
if np.abs(T[raiz,'scale'][0]-1).max()>1e-4:sys.exit('FALHOU: o Root tem escala')
while i in pai:
    i=pai[i];x=N[i]
    if any(k in x for k in('matrix','translation','rotation','scale')):sys.exit('FALHOU: '+x['name']+' tem transformacao propria')
def vezes(a,b):   # produto de quaternios
    u,w,v,z=a[:,:3],a[:,3:],b[:,:3],b[:,3:];return np.hstack([w*v+z*u+np.cross(u,v),w*z-(u*v).sum(1,keepdims=True)])
for i in fx:T[i,'translation']=gira(RQ,T[i,'translation'])+RP;T[i,'rotation']=vezes(np.repeat(RQ,F+1,0),T[i,'rotation'])
# caixa de cada peca no espaco do proprio osso
caixa={}
for q in (q for m in g['meshes'] for q in m['primitives']):
    P=dado(q['attributes']['POSITION']);W=dado(q['attributes']['WEIGHTS_0']);K=dado(q['attributes']['JOINTS_0'])[np.arange(len(P)),W.argmax(1)]
    for k in np.unique(K):
        if J[k] in fx:
            v=P[K==k]@IB[k][:3,:3].T+IB[k][:3,3];lo,hi=v.min(0),v.max(0);a=caixa.get(J[k]);caixa[J[k]]=(lo,hi) if a is None else (np.minimum(a[0],lo),np.maximum(a[1],hi))
S_=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1));q_=np.arange(F+1)
feixe={};ponto={};inicio=[];chega={};fim=0
for i,nome in fx.items():
    S,p,q=T[i,'scale'],T[i,'translation'],T[i,'rotation'];on=np.where(S.max(1)>VIS)[0]
    if not len(on) or i not in caixa:continue
    fim=max(fim,int(on[-1]));lo,hi=caixa[i]
    e=int(((hi-lo)*S[on].max(0)).argmax());A,B=(lo+hi)/2,(lo+hi)/2;A[e],B[e]=lo[e],hi[e]
    a,c=(p+gira(q,np.asarray(x)*S) for x in(A,B))
    if np.median(a[on][:,2])>np.median(c[on][:,2]):a,c,A,B=c,a,B,A
    # feixe: em algum quadro a peca liga a frente do monstro ao alvo
    cobre=(c-a)[:,2]/ALVO[2];liga=on[(cobre[on]>.4)&(np.linalg.norm(c-ALVO,axis=1)[on]<.2*ALVO[2])]
    if len(liga):
        feixe[nome]=(A,B,a,c);d=cobre[liga]*ALVO[2];cheio=liga[d>.85*d.max()];inicio.append(float(a[cheio][:,2].max()));chega[nome]=int(liga[0]);continue
    ponto[nome]=(p,on);m=on[p[on][:,2]>.9*ALVO[2]]
    if len(m):chega[nome]=int(m[0])
if CP:
    if len(CP)!=4 or not 0<=CP[0]<CP[1]<=CP[2]<CP[3]<=F:sys.exit(f'FALHOU: corpo= precisa de 4 quadros em ordem, ate {F}')
    corpo=S_((q_-CP[0])/(CP[1]-CP[0]))*(1-S_((q_-CP[2])/(CP[3]-CP[2])));chega['Root']=CP[1];fim=max(fim,CP[2])
else:corpo=np.zeros(F+1)
if not chega:sys.exit(f'FALHOU: nenhum efeito do Attack chega perto do alvo {ALVO.tolist()}')
if inicio:boca=max(inicio)
else:   # projetil: sai de onde o primeiro efeito que chega ao alvo aparece
    z=[p[on][:,2] for p,on in ponto.values()];boca=float(min((v[0] for v in z if v.max()>.9*ALVO[2] and v[0]<.6*ALVO[2]),default=.25*ALVO[2]))
if boca>.7*ALVO[2]:sys.exit('FALHOU: o efeito nasce perto demais do alvo')
# peso 0 = preso ao monstro, 1 = anda junto com o alvo. O trecho final vale 1, para o estouro nao esticar
peso=lambda z:np.maximum(np.clip((z-boca)/(.7*(ALVO[2]-boca)),0,1),corpo);L=lambda v:[round(float(x),4) for x in v];hit=min(chega.values())
W={k:L(peso(p[:,2])) for k,(p,on) in ponto.items()};W={k:v for k,v in W.items() if max(v)>0}
chao=[k for k,(p,on) in ponto.items() if k in W and p[on][:,1].max()<.05*ALVO[1]/.42]
if CP:W['Root']=L(corpo);chao=[*W,*feixe]   # no corpo a corpo o pe fica no chao: o golpe chega na altura em que foi animado
giro=S_(q_/(.6*hit))*(1-S_((q_-fim)/max(F-fim,1)));giro[-1]=0
P=np.concatenate([dado(q['attributes']['POSITION']) for m in g['meshes'] if not m['name'].startswith(('FX_','Shield')) for q in m['primitives']])
o={'fps':30,'target':L(ALVO),'rest':[0,round(float(P[:,1].min()+P[:,1].max())/2,4),0],'hit':{k:v for k,v in chega.items() if v<=hit+2},'yaw':L(giro),'weights':W,
   'feixes':{k:{'de':L(A),'ate':L(B),'pesoDe':L(peso(a[:,2])),'pesoAte':L(peso(c[:,2]))} for k,(A,B,a,c) in feixe.items()},'chao':chao}
json.dump(o,open(saida,'w'));print('ALVO',saida,round(os.path.getsize(saida)/1e3),'KB, acerta no quadro',hit,'ultimo efeito',fim,'boca z',round(boca,3),'feixes',list(feixe),'pontos',len(W),'chao',chao)
