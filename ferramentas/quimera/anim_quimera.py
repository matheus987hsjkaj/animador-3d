# Quimera: rig.blend -> 7 clipes + efeitos. uso: python anim_quimera.py SAIDA [sem_glb] [sem_fx]
import sys,os,pickle;sys.path.insert(0,'/root/w')
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.17
sc,rg,o,H,T,PAR,BO=abre('qui/rig.blend','Quimera_Rig','Quimera')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b]);NT=pickle.load(open('qui/med.pkl','rb'))['NT']
rz_=lambda a:R.from_rotvec([0,0,np.radians(a)]);ry_=lambda a:R.from_rotvec([0,np.radians(a),0]);rx_=lambda a:R.from_rotvec([np.radians(a),0,0])
FECHA=24.;LAT=rz_(-4).apply([1,0,0]);LATG=rz_(20).apply([1,0,0])
# patas: o modelo vem no meio de um passo, com uma pata no ar. APO deixa cada sola plana e a traz para a carta
PL=[(k,s) for k in 'FR' for s in 'LR'];CASA={};APO={}
for (k,s),(p,r,yw,of) in zip(PL,((-19,-16,-13,(-.005,.115)),(-20,-9,-16,(.030,-.005)),(-12,0,0,(-.025,.005)),(-5,0,-3,(-.030,-.030)))):
    q=rz_(yw)*ry_(r)*rx_(p)*rz_(-yw);m=np.isin(dm,[f'{k}Paw.{s}',f'{k}Toe.{s}']);b=H[f'{k}Paw.{s}'];z=q.apply(co[m]-b)[:,2].min();APO[k,s]=q;CASA[k,s]=A([b[0]+of[0],b[1]+of[1],-z-.001])
# hp quadril; hr/sp/ch tronco; n/h pescoco e cabeca do leao; ng/hg do bode; j/jg boca (0 fechada, 1 como no modelo)
# asa: wu sobe, ws leva para tras, wp inclina, wb dobra as pontas para tras, wc curva para baixo; dL/dR ajuste por lado
# patas FL FR RL RR: deslocamento; ..r (inclina, gira) ; c.. garras ; lp corpo no salto, lF/lB patas da frente e de tras no salto ; mb calcanhar
BASE=dict(hp=(0,0,-.052),hr=(2,5,5),sp=(0,0,0),ch=(0,-2,0),n=(0,0,2),h=(2,0,2),ng=(0,0,-6),hg=(2,0,-10),j=(.45,),jg=(.40,),wu=(4,),ws=(6,),wp=(0,),wb=(0,),wc=(0,),dL=(3,0,0),dR=(-3,0,0),
 FL=(0,0,0),FR=(0,0,0),RL=(0,0,0),RR=(0,0,0),FLr=(0,0),FRr=(0,0),RLr=(0,0),RRr=(0,0),cF=(0,),cR=(0,),mb=(0,),lp=(0,0,0),lF=(0,0,0),lB=(0,0,0),tl=(0,0),tc=(0,0),tw=(0,)*(2*NT),sc=(0,0),tr=(0,),rz=(0,))
curve=fcurva(BASE);err={}
SEP=dict(n=A([0,0,-4.]),h=A([0,-1,-3.]),ng=A([0,2,8.]),hg=A([0,1,5.]))   # afasta as duas cabecas
def solve(P,t=0,N=1):
    P={**P,**{k:P[k]+v for k,v in SEP.items()}}
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p]);tr=P['tr'][0]*A([sin(t*2.6),sin(t*3.4+1)*.7,sin(t*2.1+2)*.8])
    Q['Hips']=E3(P['hr']);X['Hips']=X['Root']+H['Hips']+P['hp']+P['lp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']+tr*.5);X['Chest']=pl('Chest','Spine')
    for a,nk,hd,jw,v,w,j,L,k in(('','Neck','Head','Jaw','n','h','j',LAT,1),('G','NeckG','HeadG','JawG','ng','hg','jg',LATG,-1)):
        X[nk]=pl(nk,'Chest');Q[nk]=Q['Chest']*E3(P[v]);X[hd]=pl(hd,nk);Q[hd]=Q[nk]*E3(P[w]+tr*[1.6,k*1.6,1.2]);X[jw]=pl(jw,hd);Q[jw]=Q[hd]*R.from_rotvec(L*np.radians(-(1-P[j][0])*FECHA))
    for s,q in(('L',1),('R',-1)):
        w1=f'Wing1.{s}';dd=P['d'+s];wu,ws,wp,wb,wc=[P[k][0] for k in('wu','ws','wp','wb','wc')];wu+=dd[0];ws+=dd[1];wp+=dd[2];X[w1]=pl(w1,'Chest');Q[w1]=Q['Chest']*rz_(ws*q)*ry_(-wu*q)*rx_(wp)
        for i,k in((2,.7),(3,1.),(4,1.)):S[f'Wing{i}.{s}']=rz_(wb*q*k)*ry_(wc*q*k)
    for k,s in PL:
        fr=k=='F';m=1 if s=='L' else -1;up,lo,pw,to=[f'{k}{v}.{s}' for v in('Up','Low','Paw','Toe')];r=P[k+s+'r'];yaw=rz_(r[1]*m);Q[pw]=yaw*rx_(r[0])*APO[k,s];X[pw]=X['Root']+CASA[k,s]+P[k+s]*[m,1,1]+P['lF' if fr else 'lB'];X[up]=pl(up,'Chest' if fr else 'Hips')
        if fr:end,an=pw,X[pw]
        else:
            end=f'RHock.{s}';Q[end]=yaw*rx_(P['mb'][0]+.5*r[0])*sl(I,APO[k,s],.6);an=X[pw]+Q[end].apply(H[end]-H[pw])
        a_,b_=ln(up,lo),ln(lo,end);u0=nz(H[end]-H[up]);r0=H[lo]-H[up];u=nz(an-X[up]);pole=(swing(Q['Hips'].apply(u0),u)*sl(I,Q['Hips'],.7)*sl(I,yaw,.6)).apply(r0-u0*(r0@u0));kn,an2,er=ik(X[up],an,a_,b_,pole);err[k+s]=max(err.get(k+s,0),abs(er))
        B_=Q['Chest' if fr else 'Hips'];Q[up]=B_*swing(H[lo]-H[up],B_.inv().apply(kn-X[up]));X[lo]=kn;Q[lo]=Q[up]*swing(H[end]-H[lo],Q[up].inv().apply(an2-kn));X[end]=an2
        if not fr:X[pw]=an2+Q[end].apply(H[pw]-H[end])
        X[to]=pl(to,pw);Q[to]=Q[pw]*rx_(P['cF' if fr else 'cR'][0])
    tb=sl(I,Q['Hips'].inv(),.75)   # a cauda resiste ao giro do quadril
    for i in range(NT):
        w=P['tw'][2*i:2*i+2];k=1. if i<3 else .3;e=E3((P['tl'][0]*k+P['tc'][0]*(i>3)+w[0],0,P['tl'][1]*k+P['tc'][1]*(i>3)+w[1]));S[f'Tail{i+1:02d}']=tb*e if i==0 else e
    S[f'Tail{NT:02d}']=S[f'Tail{NT:02d}']*E3((P['sc'][0],0,P['sc'][1]));return Q,X,S
SEC=[(f'Wing{k}.{s}',f'Wing{k-1}.{s}',20-1.5*(k-2),.55,.09,13) for s in 'LR' for k in(2,3,4)]+[(f'Tail{i+1:02d}','Hips' if i==0 else f'Tail{i:02d}',14-.4*i,.62,.030,8) for i in range(NT)]
exec(open('/root/w/clipes_quimera.py').read())
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    _q={}
    def quadro(nm,f):
        if (nm,f) not in _q:
            Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
            for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
            _q[nm,f]=(Q,X)
        return _q[nm,f]
    if 'sem_fx' in sys.argv:
        H0=monta_fx((),escudo(SH,SHY),SHY)
        def fx(clip,f,Q,X):r={q:(H0[q],I,(.001,)*3) for q in H0};fx_escudo(r,H0,clip,f);return r
    else:exec(open('/root/w/fx_quimera.py').read())
    # efeito escondido espera no lugar do quadro vizinho em que aparece, para nao piscar fora do lugar a 60 quadros por segundo
    fx_cru=fx;_fx={}
    def fx(clip,f,Q,X):
        if clip not in _fx:
            L=[fx_cru(clip,i,*quadro(clip,i)) for i in range(CL[clip][1]+1)];S_=[dict(r) for r in L]
            for b in L[0]:
                if b=='fx_shield':continue
                v=[i for i in range(len(L)) if max(L[i][b][2])>.0011]
                if v:
                    for i in range(len(L)):
                        if i not in v:k=min(v,key=lambda j:abs(j-i));S_[i][b]=(L[k][b][0],L[k][b][1],L[i][b][2])
            _fx[clip]=S_
        return _fx[clip][f]
    for nm in ORDER:
        err.clear();[solve(CL[nm][0](f),f) for f in range(CL[nm][1]+1)];mn={}
        for f in range(0,CL[nm][1]+1,2):
            Q,X=quadro(nm,f)
            for g in set(dm):
                k=(X[g]+Q[g].apply(co[dm==g][::3]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],'perna fora do alcance',{k:round(float(v),3) for k,v in err.items() if v>1e-4},'abaixo do chao',{k:v for k,v in mn.items() if v[0]<-.006})
    for f in range(HITQ-4,HITQ+5,2):Q,X=quadro('Attack',f);print('garras no ataque',f,[(X[k]+Q[k].apply([0,-.05,-.03])).round(2).tolist() for k in('FToe.L','FToe.R')])
    grava(CL,ORDER,quadro,fx,OUT)
    if 'sem_glb' not in sys.argv:exporta(OUT)
