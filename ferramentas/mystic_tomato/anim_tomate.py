# Mystic Tomato: rig.blend -> 7 clipes + efeitos. uso: python anim_tomate.py SAIDA [sem_glb]
import sys,os;sys.path.insert(0,'/root/w')
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.11
sc,rg,o,H,T,PAR,BO=abre('tomate/rig.blend','Mystic_Tomato_Rig','Mystic_Tomato')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];n=len(co);WT=np.zeros((n,len(gn)))
for v in o.data.vertices:
    for g in v.groups:WT[v.index,g.group]=g.weight
dm=A(gn)[WT.argmax(1)];CEN=H['Hips'];ALT=float(CEN[2])
# amostra da casca que pode tocar o chao: o corpo se apoia sozinho no ponto mais baixo
CB=['Hips','Base','Head','Jaw','Side.L','Side.R','Back'];_k=[gn.index(b) for b in CB];_m=np.where((WT[:,_k].sum(1)>.98)&(np.arange(n)%5==0)&((co[:,2]<.70)|(np.arange(n)%15==0)))[0];AM=co[_m];AW=WT[_m][:,_k];AW/=AW.sum(1)[:,None]
print('amostra do chao',len(_m))
PL=[A(q) for q in((-.15,-.29,.37),(-.05,-.32,.36),(.06,-.31,.36))]
LFS=[b for b in BO if b.startswith('Leaf')];C0=H['Stem1']
EX_L={b:nz(cruz3([0,0,1.],(T[b]-H[b])*[1,1,0])) for b in LFS}   # eixo que levanta cada folha
# hp desloca; hr corpo (inclina para a frente, rola, gira); sq estica(+)/achata(-) em altura; ar altura do salto; hd cabeca (inclina, rola, gira); jw queixo abre
# br/ck sobrancelha e bochecha (E,D) sobem; tg lingua por junta (dobra, lado); tl lingua para fora; cb cabo (frente, lado); fo folhas levantam; bj bojo extra; rl quanto rola em vez de escorregar; gy giro; rz raiz
BASE=dict(hp=(0,0,0),hr=(0,0,0),sq=(0,),ar=(0,),hd=(0,0,0),jw=(0,),br=(0,0),ck=(0,0),tg=(0,0),tl=(0,),cb=(0,0),fo=(0,),bj=(0,),rl=(1,),gy=(0,),rz=(0,))
DV={};curve=fcurva(BASE);err={}
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};sq=float(P['sq'][0]);bj=float(P['bj'][0]);rl=float(P['rl'][0]);a,b_,c=[float(v) for v in P['hr']]
    G=R.from_rotvec([0,0,np.radians(P['gy'][0]+c)]);q=G*E3((a,b_,0));Q['Hips']=q;h=ALT+.3*sq
    sh=G.apply(A([h*np.radians(b_),-h*np.radians(a),0]))*rl;x0=CEN+A(P['hp'])+sh;X['Hips']=x0.copy()
    loc=lambda b,d=(0,0,0):X['Hips']+q.apply(H[b]-CEN+A(d,float))
    Q['Base']=q;Q['Head']=q*E3(P['hd']);Q['Jaw']=q*E3((P['jw'][0],0,0))
    X['Base']=loc('Base',(0,0,-.5*sq));X['Head']=loc('Head',(0,0,.5*sq));X['Jaw']=loc('Jaw',(0,.22*sq-.10*bj,.22*sq))
    e=-.46*sq+bj
    for k,d in(('Side.L',(e,0,0)),('Side.R',(-e,0,0)),('Back',(0,e,0))):Q[k]=q;X[k]=loc(k,d)
    p=np.zeros((len(AM),3))
    for i,k in enumerate(CB):p+=AW[:,i,None]*(X[k]+Q[k].apply(AM-H[k]))
    dz=float(P['ar'][0])-p[:,2].min()
    for k in CB:X[k]=X[k]+A([0,0,dz+P['rz'][0]])
    Rh=Q['Head'];Rj=Q['Jaw'];g=0.   # quanto os dentes de cima desceram sobre a lingua, no espaco do queixo
    for u in PL:g=min(g,float(Rj.inv().apply(X['Head']+Rh.apply(u-H['Head'])-X['Jaw']-Rj.apply(u-H['Jaw']))[2]))
    Q['Tongue0']=Rj;X['Tongue0']=X['Jaw']+Rj.apply(H['Tongue0']-H['Jaw']+A([0,0,max(g,-.075)*.92]));err['dente sobre lingua']=max(err.get('dente sobre lingua',0),-g)
    for i,s in enumerate('LR'):
        for k,v in(('Brow.',P['br'][i]),('Cheek.',P['ck'][i])):Q[k+s]=Rh;X[k+s]=X['Head']+Rh.apply(H[k+s]-H['Head']+A([0,-.10*max(-v,0) if k=='Brow.' else 0,v]))
    f,l=P['cb'];S['Stem1']=E3((f*.7,l*.7,0));S['Stem2']=E3((f*1.2,l*1.2,0));S['Stem3']=E3((f*1.3,l*1.3,0))
    for k in LFS:S[k]=R.from_rotvec(-EX_L[k]*np.radians(P['fo'][0]))
    d,l=P['tg']
    for i in range(1,5):S[f'Tongue{i}']=E3((d*(.6,1,1.1,1.2)[i-1],0,l*(.6,1,1.1,1.2)[i-1]))
    return Q,X,S
SEC=[('Stem1','Head',19,.24,.10,16),('Stem2','Stem1',16,.20,.16,24),('Stem3','Stem2',14,.18,.18,28)]+[(k,'Head',22,.28,.09,12) for k in LFS]
SEC+=[('Tongue1','Tongue0',22,.40,.05,6),('Tongue2','Tongue1',18,.30,.12,14),('Tongue3','Tongue2',16,.26,.16,20),('Tongue4','Tongue3',14,.24,.18,24)]
exec(open('/root/w/clipes_tomate.py').read())
if os.path.exists('/root/w/fx_tomate.py') and not os.environ.get('SEMFX'):exec(open('/root/w/fx_tomate.py').read())
else:H0=monta_fx((),escudo(SH,SHY),SHY);fx=lambda c,f,Q,X:(lambda r:(fx_escudo(r,H0,c,f),r)[1])({'fx_shield':(H0['fx_shield'],I,(.001,)*3)})
def pele(Q,X):
    p=np.zeros((n,3))
    for i,b in enumerate(gn):
        m=WT[:,i]>0
        if m.any():p[m]+=WT[m,i,None]*(X[b]+Q[b].apply(co[m]-H[b]))
    return p
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    def quadro(nm,f):
        Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
        for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
        return Q,X
    # medidas: fundo no chao, deslize do ponto de apoio, pele esticada
    ed=np.array([e.vertices[:] for e in o.data.edges]);l0=np.linalg.norm(co[ed[:,0]]-co[ed[:,1]],axis=1)
    for nm in ORDER:
        err.clear();an=None;ds=[];mn=(9,0);es=(0,0);ls=(9,0)
        for f in range(CL[nm][1]+1):
            Q,X=quadro(nm,f);p=pele(Q,X);z=p[:,2]-X['Root'][2]
            if z.min()<mn[0]:mn=(round(float(z.min()),4),f,str(dm[z.argmin()]))
            if an is not None:
                c=(z<.006)&(zan<.006)
                if c.sum()>3:
                    d=float(np.median(np.linalg.norm((p-an)[c,:2],axis=1)))
                    if d>.003:ds.append((f,round(d,3)))
            if f%3==0:
                l1=np.linalg.norm(p[ed[:,0]]-p[ed[:,1]],axis=1);k=int(((l1/np.maximum(l0,.003)>2.2)&(l1>.015)).sum())
                if k>es[0]:es=(k,f)
            an,zan=p,z
        print(nm,CL[nm][1],{k:round(v,3) for k,v in err.items()},'fundo',mn,'deslizes',ds,'arestas esticadas',es)
    if os.environ.get('MEDE'):sys.exit()
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
