# Morphing Jar: rig.blend -> 7 clipes + efeitos. uso: python anim_jarro.py SAIDA [sem_glb]
import sys,os;sys.path.insert(0,'/root/w')
from motor import *
from math import sin,cos
OUT=sys.argv[1] if len(sys.argv)>1 else 'jarro/x';SH='/root/w/escudo.glb';SHY=-.12
sc,rg,o,H,T,PAR,BO=abre('jarro/rig.blend','Morphing_Jar_Rig','Morphing_Jar')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];n=len(co);WT=np.zeros((n,len(gn)))
for v in o.data.vertices:
    for g in v.groups:WT[v.index,g.group]=g.weight
dm=A(gn)[WT.argmax(1)];CEN=H['Hips'];EB=A([0.,-.2024,.9793]);VB=A([0.,-.9793,-.2024])   # eixo da boca do pote e direcao para a frente nela
# amostra da casca que pode tocar o chao: o pote se apoia sozinho no ponto mais baixo
RIM=['Rim.F','Rim.B','Rim.L','Rim.R'];BOJ=['Front','Back','Side.L','Side.R'];CB=['Hips','Base','Head']+BOJ+RIM
_k=[gn.index(b) for b in CB];_m=np.where((WT[:,_k].sum(1)>.98)&((np.arange(n)%6==0)|(co[:,2]<.035)))[0];AM=co[_m];AW=WT[_m][:,_k];AW/=AW.sum(1)[:,None];print('amostra do chao',len(_m))
# hp desloca; hr pote (inclina para a frente, rola, gira); wa/wp bamboleio: inclina wa graus para o lado wp (graus, 0=frente); sq estica(+)/achata(-); bj incha; ar altura do salto
# nk pescoco (frente, rola, torce); ov boca do pote oval (+ larga); op boca do pote abre; fc rosto sobe(+)/afunda(-); fa rosto (inclina, rola, gira); tu dentes de cima sobem; jw queixo abre
# ey olho (frente, rola); ir iris (frente, lado); ip iris para dentro; lt/lb palpebras fecham (graus); gy giro; rz raiz
BASE=dict(hp=(0,0,0),hr=(0,0,0),wa=(0,),wp=(0,),sq=(0,),bj=(0,),ar=(0,),nk=(0,0,0),ov=(0,),op=(0,),fc=(0,),fa=(0,0,0),tu=(0,),jw=(0,),ey=(0,0),ir=(0,0),ip=(0,),lt=(0,),lb=(0,),gy=(0,),rz=(0,))
DV={};curve=fcurva(BASE);err={}
def solve(P,t=0,N=1):
    g=lambda k:float(P[k][0]);Q={'Root':I};X={'Root':A([0,0,g('rz')])};S={};sq,bj=g('sq'),g('bj');a,b_,c=[float(v) for v in P['hr']];wp=np.radians(g('wp'))
    G=R.from_rotvec([0,0,np.radians(g('gy')+c)]);q=R.from_rotvec(np.radians(g('wa'))*A([cos(wp),sin(wp),0.]))*G*E3((a,b_,0))
    Q['Hips']=q;X['Hips']=CEN+A(P['hp'],float)
    loc=lambda b,d=(0,0,0):X['Hips']+q.apply(H[b]-CEN+A(d,float))
    Q['Base']=q;X['Base']=loc('Base',(0,0,-.35*sq));nk=E3(P['nk']);Q['Head']=q*nk;X['Head']=loc('Head',(0,0,.65*sq));tf,tl=[float(v) for v in P['nk'][:2]]
    e=-.42*sq+bj;fo=.0011
    for k,d in(('Front',(0,-e-fo*max(tf,-4),0)),('Back',(0,e+fo*max(-tf,-4)*.6,0)),('Side.L',(e+fo*max(tl,0),0,0)),('Side.R',(-e-fo*max(-tl,0),0,0))):Q[k]=q*E3((tf*.35,tl*.35,0));X[k]=loc(k,(d[0],d[1],.15*sq))
    Rh=Q['Head'];ov,op=g('ov'),g('op')
    for k,d in(('Rim.F',VB*(op-ov)),('Rim.B',-VB*(op-ov)),('Rim.L',A([op+ov,0,0])),('Rim.R',A([-op-ov,0,0]))):Q[k]=Rh;X[k]=X['Head']+Rh.apply(H[k]-H['Head']+d)
    Q['Face']=Rh*E3(P['fa']);X['Face']=X['Head']+Rh.apply(H['Face']-H['Head']+EB*g('fc'))
    for k,v in(('Teeth',-g('tu')),('Jaw',g('jw'))):Q[k]=Q['Face']*E3((v,0,0));X[k]=X['Face']+Q['Face'].apply(H[k]-H['Face'])
    p=np.zeros((len(AM),3))
    for i,k in enumerate(CB):p+=AW[:,i,None]*(X[k]+Q[k].apply(AM-H[k]))
    dz=A([0,0,g('ar')-p[:,2].min()+g('rz')])
    if 'cz' in P:dz=A([0,0,max(float(P['cz'])-X['Hips'][2],dz[2])])   # em voo quem manda e a altura do centro, para a cambalhota nao subir e descer
    for k in X:
        if k!='Root':X[k]=X[k]+dz
    ey=P['ey'];S['Eye']=E3((ey[0],ey[1],0));S['Iris']=E3((P['ir'][0],P['ir'][1],0));S['Lid.T']=E3((g('lt'),0,0));S['Lid.B']=E3((-g('lb'),0,0));S['ip']=g('ip');return Q,X,S
def filhos(Q,X,S,qe=None):   # olho (com a mola, se houver) e o que anda nele
    Q['Eye']=Q['Face']*(S['Eye'] if qe is None else qe);X['Eye']=X['Face']+Q['Face'].apply(H['Eye']-H['Face'])
    S['Globo']=I
    for k in('Iris','Globo','Lid.T','Lid.B'):Q[k]=Q['Eye']*S[k];X[k]=X['Eye']+Q['Eye'].apply(H[k]-H['Eye'])
    X['Iris']=X['Iris']-Q['Iris'].apply(EB)*S['ip'];X['Globo']=X['Globo']-Q['Eye'].apply(EB)*S['ip']*.8;return Q,X
SEC=[('Eye','Face',21,.24,.05,9)]
def pele(Q,X):
    p=np.zeros((n,3))
    for i,b in enumerate(gn):
        m=WT[:,i]>0
        if m.any():p[m]+=WT[m,i,None]*(X[b]+Q[b].apply(co[m]-H[b]))
    return p
if os.environ.get('POSE'):raise SystemExit
exec(open('/root/w/clipes_jarro.py').read())
if os.path.exists('/root/w/fx_jarro.py') and not os.environ.get('SEMFX'):exec(open('/root/w/fx_jarro.py').read())
else:H0=monta_fx((),escudo(SH,SHY),SHY);fx=lambda c,f,Q,X:(lambda r:(fx_escudo(r,H0,c,f),r)[1])({'fx_shield':(H0['fx_shield'],I,(.001,)*3)})
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    def quadro(nm,f):
        Q,X,S=solve(CL[nm][0](f),f,CL[nm][1]);return filhos(Q,X,S,SEC_F[nm][f]['Eye'])
    # medidas: fundo no chao, deslize do ponto de apoio, velocidade, pele esticada
    ed=np.array([e.vertices[:] for e in o.data.edges]);l0=np.linalg.norm(co[ed[:,0]]-co[ed[:,1]],axis=1)
    for nm in ORDER:
        an=None;ds=[];mn=(9,0);es=(0,0);vm=(0,0)
        for f in range(CL[nm][1]+1):
            Q,X=quadro(nm,f);p=pele(Q,X);z=p[:,2]-X['Root'][2]
            if z.min()<mn[0]:mn=(round(float(z.min()),4),f,str(dm[z.argmin()]))
            if an is not None:
                c=(z<.006)&(zan<.006);v=float(np.percentile(np.linalg.norm(p-an,axis=1),95)*30/.547);vm=max(vm,(round(v,2),f))
                if c.sum()>3:
                    d=float(np.median(np.linalg.norm((p-an)[c,:2],axis=1)))
                    if d>.003:ds.append((f,round(d,3)))
            if f%3==0:
                l1=np.linalg.norm(p[ed[:,0]]-p[ed[:,1]],axis=1);k=int(((l1/np.maximum(l0,.003)>2.2)&(l1>.015)).sum())
                if k>es[0]:es=(k,f)
            an,zan=p,z
        print(nm,CL[nm][1],'fundo',mn,'pico alturas/s',vm,'deslizes',ds,'arestas esticadas',es)
    if os.environ.get('MEDE'):sys.exit()
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
