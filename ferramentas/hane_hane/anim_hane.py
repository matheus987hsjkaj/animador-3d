# Hane-Hane: rig.blend -> 7 clipes + efeitos. uso: python anim_hane.py SAIDA [sem_glb]
import sys,os;sys.path.insert(0,'/root/w')
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=.05
sc,rg,o,H,T,PAR,BO=abre('hane/rig.blend','Hane_Hane_Rig','Hane_Hane')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];n=len(co);WT=np.zeros((n,len(gn)))
for v in o.data.vertices:
    for g in v.groups:WT[v.index,g.group]=g.weight
dm=A(gn)[WT.argmax(1)]
GN=nz(A([.001,-.999,.049]));COL=[f'Collar{i+1:02d}' for i in range(10)];G1=nz(cruz3([0,0,1.],GN));G1*=np.sign(G1[0]);G2=cruz3(GN,G1);G2*=np.sign(G2[2])
CU=[nz((T[c]-H[c])-GN*((T[c]-H[c])@GN)) for c in COL];CX=[cruz3(u,GN) for u in CU]   # eixo que dobra cada gomo para a frente
FE='ABC';FD={k:nz((T[f'Feather{k}2']-H[f'Feather{k}1'])) for k in FE};FD={k:nz(v-GN*(v@GN)) for k,v in FD.items()};FX_={k:cruz3(v,GN) for k,v in FD.items()}
UX=nz(A([.6629,-.0651,.7458]));lam=co[(dm=='Axe')&(co[:,0]>.25)];BD=lam.mean(0)-H['Axe'];BD=nz(BD-UX*(BD@UX))   # cabo e direcao da lamina na pose do modelo
# machado em pe com a lamina para a frente = orientacao neutra; (inclina, rola, gira, torce)
_K=R.from_matrix(np.c_[cruz3(-BD,UX),-BD,UX]).inv()
if np.linalg.norm(_K.apply(UX)-[0,0,1])>1e-3 or np.linalg.norm(_K.apply(BD)-[0,-1,0])>1e-3:raise SystemExit('base do machado errada %s %s'%(_K.apply(UX),_K.apply(BD)))
roll0=np.degrees(np.arcsin(UX[0]));tilt0=np.degrees(np.arctan2(-UX[1],UX[2]));_q=E3((tilt0,roll0,0)).inv();sb=_q.apply(BD);spin0=float(np.degrees(np.arctan2(sb[0],-sb[1])));AO0=(tilt0,roll0,0.,spin0)
AXQ=lambda a:E3(a[:3])*R.from_rotvec([0,0,np.radians(a[3])])*_K
print('machado: inclina,rola,gira,torce',np.round(AO0,2),'erro',np.degrees(AXQ(AO0).magnitude()).round(4),'boca da lamina',lam.shape)
# hp desloca tudo; hr inclina, rola, gira; ht cabeca desloca; hd cabeca inclina, rola, gira; nz nariz (dobra, lado); ey olhos (E,D); ck bochechas; go gola fecha para a frente; gw,gp onda na gola
# pA pB pC penas (dobra para a frente, lado); ax punho no espaco, a partir da pose do modelo; ao orientacao; hs punhos correm no cabo (D,E); hg punhos giram no cabo; gy gira em volta da carta; rz raiz
BASE=dict(hp=(0,0,0),hr=(0,0,0),ht=(0,0,0),hd=(0,0,0),nz=(0,0),ey=(0,0),ck=(0,0),go=(0,),gw=(0,),gp=(0,),pA=(0,0),pB=(0,0),pC=(0,0),ax=(0,0,0),ao=AO0,hs=(0,0),hg=(0,0),gy=(0,),rz=(0,))
curve=fcurva(BASE)
def solve(P,t=0,N=1):
    G=R.from_rotvec([0,0,np.radians(P['gy'][0])]);Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={}
    q=G*E3(P['hr']);Q['Hips']=q;X['Hips']=X['Root']+G.apply(H['Hips']*[1,1,0]+A(P['hp'])*[1,1,0])+[0,0,H['Hips'][2]+P['hp'][2]]
    pl=lambda b,p,d=(0,0,0):X[p]+Q[p].apply(H[b]-H[p]+A(d,float))
    Q['Head']=qh=q*E3(P['hd']);X['Head']=pl('Head','Hips',P['ht'])
    for i,s in enumerate('LR'):
        Q['Eye.'+s]=qh*E3((P['ey'][i],0,0));X['Eye.'+s]=pl('Eye.'+s,'Head');c=P['ck'][i];Q['Cheek.'+s]=qh;X['Cheek.'+s]=pl('Cheek.'+s,'Head',(c*(.5 if s=='L' else -.5),-c,0))
    f,l=P['nz'];S['Nose1']=E3((f*.6,l*.6,0));S['Nose2']=E3((f*.8,l*.8,0))
    for i,c in enumerate(COL):S[c]=R.from_rotvec(CX[i]*np.radians(P['go'][0]+P['gw'][0]*np.sin(2*pi*i/5-np.radians(P['gp'][0]))))
    for k in FE:
        d,l=P['p'+k]
        for i,w in enumerate((.42,.26,.19,.13)):S[f'Feather{k}{i+1}']=R.from_rotvec(FX_[k]*np.radians(d*w))*R.from_rotvec(GN*np.radians(l*w))
    qa=Q['Axe']=q*AXQ(P['ao']);X['Axe']=pl('Axe','Hips',P['ax'])
    for i,s in enumerate('RL'):Q['Hand.'+s]=qa*R.from_rotvec(UX*np.radians(P['hg'][i]));X['Hand.'+s]=pl('Hand.'+s,'Axe',UX*P['hs'][i])
    for k in 'AB':
        for i in range(3):S[f'Ribbon{k}{i+1}']=I
    return Q,X,S
SEC=[(c,'Head',24,.30,.10,13) for c in COL]+[('Nose1','Head',19,.26,.10,14),('Nose2','Nose1',16,.20,.20,26)]
for k in FE:SEC+=[(f'Feather{k}{i+1}','Head' if i==0 else f'Feather{k}{i}',(20,17,15,13)[i],(.34,.28,.25,.24)[i],(.10,.13,.16,.18)[i],(12,16,18,20)[i]) for i in range(4)]
for k in 'AB':SEC+=[(f'Ribbon{k}{i+1}','Axe' if i==0 else f'Ribbon{k}{i}',(13,11,10)[i],.30,(.16,.2,.24)[i],(38,34,34)[i]) for i in range(3)]
exec(open('/root/w/clipes_hane.py').read())
if os.path.exists('/root/w/fx_hane.py') and not os.environ.get('SEMFX'):exec(open('/root/w/fx_hane.py').read())
else:H0=monta_fx((),escudo(SH,SHY),SHY);fx=lambda c,f,Q,X:(lambda r:(fx_escudo(r,H0,c,f),r)[1])({'fx_shield':(H0['fx_shield'],I,(.001,)*3)})
def pele(Q,X):
    p=np.zeros((n,3))
    for i,b in enumerate(gn):
        m=WT[:,i]>0
        if m.any():p[m]+=WT[m,i,None]*(X[b]+Q[b].apply(co[m]-H[b]))
    return p
def quadro(nm,f):
    Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
    for b,p,*_ in SEC:
        rl=SEC_F[nm][f][b]
        if b[:4]=='Nose':   # o nariz so dobra para fora: para dentro ele entraria nos dentes
            v=rl.as_rotvec();lm=.012
            v[0]=lm*np.tanh(v[0]/lm) if v[0]>0 else .20*np.tanh(v[0]/.20)
            v[1]=.055*np.tanh(v[1]/.055);rl=R.from_rotvec(v)
        X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*rl
    return Q,X
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    ed=np.array([e.vertices[:] for e in o.data.edges]);l0=np.linalg.norm(co[ed[:,0]]-co[ed[:,1]],axis=1);cab=~np.isin(dm,['Axe','Hand.R','Hand.L'])&~np.char.startswith(dm.astype(str),'Ribbon')
    GR={'rosto':cab&~np.char.startswith(dm.astype(str),'Coll')&~np.char.startswith(dm.astype(str),'Feather'),'gola':np.char.startswith(dm.astype(str),'Coll'),'A':np.char.startswith(dm.astype(str),'FeatherA'),'B':np.char.startswith(dm.astype(str),'FeatherB'),'C':np.char.startswith(dm.astype(str),'FeatherC'),'machado':dm=='Axe','maoR':dm=='Hand.R','maoL':dm=='Hand.L','fitas':np.char.startswith(dm.astype(str),'Ribbon')}
    for nm in ORDER:
        mn=(9,0);es=(0,0);an=None;vm=(0,0);ct=[]
        for f in range(CL[nm][1]+1):
            Q,X=quadro(nm,f);p=pele(Q,X);z=p[:,2]-X['Root'][2]
            if z.min()<mn[0]:mn=(round(float(z.min()),4),f,str(dm[z.argmin()]))
            if an is not None:v=float(np.percentile(np.linalg.norm(p-an,axis=1),95))*30/.888;vm=max(vm,(round(v,2),f))
            an=p
            if f%3==0:
                l1=np.linalg.norm(p[ed[:,0]]-p[ed[:,1]],axis=1);k=int(((l1/np.maximum(l0,.003)>2.2)&(l1>.015)).sum())
                if k>es[0]:es=(k,f)
        if os.environ.get('PARTES'):
            for f in map(int,os.environ['PARTES'].split(',')):
                if f<=CL[nm][1]:Q,X=quadro(nm,f);p=pele(Q,X);print('  ',nm,f,{g:round(float(p[m,2].min()-X['Root'][2]),3) for g,m in GR.items()})
        print(nm,CL[nm][1],'fundo',mn,'arestas esticadas',es,'pico de velocidade (alturas/s)',vm)
    if os.environ.get('MEDE'):sys.exit()
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
