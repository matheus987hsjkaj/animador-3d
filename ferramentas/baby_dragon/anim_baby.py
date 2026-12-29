# Baby Dragon: rig.blend -> 7 clipes + efeitos. uso: python anim_baby.py SAIDA [sem_glb] [sem_fx]
import sys,os;sys.path.insert(0,'/root/w')
import motor as m_;from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.13;SHZ=.12   # escudo mais alto: ele voa

sc,rg,o,H,T,PAR,BO=abre('baby/rig.blend','Baby_Dragon_Rig','Baby_Dragon')
co=A([v.co for v in o.data.vertices]);nrm=A([v.normal for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b]);NT=8
GARG,BOCA=A([0,-.125,.672]),A([0,-.235,.615]);EIXO=nz(BOCA-GARG);NARIZ=A([0,-.262,.690]);FECHA=21.
# o modelo vem na ponta dos pes: a sola gira para ficar reta no chao
F0={};DZ={}
for s in 'LR':
    m=(dm=='Foot.'+s)|(dm=='Toes.'+s);k=m&(nrm[:,2]<-.75);n_=np.linalg.svd(co[k]-co[k].mean(0))[2][2];n_=n_*np.sign(n_[2]);F0[s]=swing(n_,[0,0,1]);p=H['Toes.'+s]+F0[s].apply(co[m]-H['Toes.'+s]);DZ[s]=-p[:,2].min();print('sola',s,'giro',round(np.degrees(F0[s].magnitude()),1),'sobe',round(DZ[s],3),'min',round(p[:,2].min()+DZ[s],3))
# hp quadril; hr/sp/ch tronco; h cabeca (absoluta; negativo ergue); j boca (0 fechada, 1 como no modelo); am/mx mira a boca no ponto mx; bl barriga cheia
# asa: wu sobe, ws leva para tras, wp inclina, wf fecha o leque, wc curva as pontas. braco: a=(para a frente, abre para cima, gira no eixo), e=cotovelo (dobradica), g=punho (dobra, lado)
# vo: 1 voando (pernas penduradas no quadril), 0 pes na carta. fa: forca da batida de asas; wu/ws/wp dizem onde a asa esta no alto da batida
BASE=dict(hp=(0,0,.200),hr=(15,0,0),sp=(4,0,0),ch=(2,0,0),vo=(1,),fa=(1,),h=(6,0,0),j=(.75,),am=(0,),mx=(0,-2.2,.30),bl=(0,),wu=(2,),ws=(19,),wp=(0,),wf=(-4,),wc=(0,),dL=(0,0),dR=(0,0),
 aL=(-4,0,0),aR=(-4,0,0),eL=(24,),eR=(24,),gL=(4,0),gR=(4,0),
 pL=(-.012,.030,.030),pLr=(14,0,0),pR=(.012,.045,.020),pRr=(18,0,0),kn=(0,),mm=(0,),tl=(0,0),tc=(0,0),tw=(0,)*(2*NT),tr=(0,),rz=(0,),ry=(0,))
DV=json.load(open('desvio_baby.json')) if os.path.exists('desvio_baby.json') else {}
curve=fcurva(BASE);err={}
UA={s:nz(H['Forearm.'+s]-H['UpperArm.'+s]) for s in 'LR'};HG={s:nz(np.cross(UA[s],A([-.35*q,-.85,.45]))) for s,q in(('L',1),('R',-1))}   # eixo do cotovelo: dobra para a frente e para cima
FA={s:nz(T['Hand.'+s]-H['Hand.'+s]) for s in 'LR'}
rv=lambda v,a:R.from_rotvec(A(v,float)*np.radians(a))
def solve(P,t=0,N=1):
    S={};Q={'Root':E3((0,0,P['ry'][0]))};X={'Root':A([0,0,P['rz'][0]])};R0=Q['Root'];pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    tr=P['tr'][0]*A([np.sin(t*2.6),np.sin(t*3.4+1)*.7,np.sin(t*2.1+2)*.8])
    Q['Hips']=R0*E3(P['hr']);X['Hips']=X['Root']+R0.apply(H['Hips']+P['hp']);Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']+tr);X['Chest']=pl('Chest','Spine')
    q0=R0*E3(P['h']+tr*1.6);qh=q0;am=P['am'][0]
    for it in range(5 if am>1e-3 else 1):
        if am>1e-3:
            m0=X['Head']+qh.apply(GARG-H['Head']) if it else A([0,-.15,.62]);qh=sl(q0,swing(EIXO,P['mx']-m0),am)
        X['Neck']=pl('Neck','Chest');Q['Neck']=sl(Q['Chest'],qh,.5);X['Head']=pl('Head','Neck');Q['Head']=qh
    X['Jaw']=pl('Jaw','Head');Q['Jaw']=qh*E3((-(1-P['j'][0])*FECHA,0,0));X['Belly']=pl('Belly','Spine');Q['Belly']=Q['Spine']
    for s,q in(('L',1),('R',-1)):
        ua,fo,ha=[k+'.'+s for k in('UpperArm','Forearm','Hand')];a=P['a'+s];X[ua]=pl(ua,'Chest');Q[ua]=Q['Chest']*rv([-1,0,0],a[0])*rv([0,-q,0],a[1])*rv(UA[s]*q,a[2]);X[fo]=pl(fo,ua);Q[fo]=Q[ua]*rv(HG[s],P['e'+s][0]);X[ha]=pl(ha,fo);Q[ha]=Q[fo]*rv(HG[s],P['g'+s][0])*rv(np.cross(FA[s],HG[s])*q,P['g'+s][1])
        w1,w2=f'Wing1.{s}',f'Wing2.{s}';dd=P['d'+s];wu,ws,wp,wf,wc=[P[k][0] for k in('wu','ws','wp','wf','wc')];wu+=dd[0];ws+=dd[1];X[w1]=pl(w1,'Chest')
        rel=rv([0,0,q],ws)*rv([0,-q,0],wu)*rv([1,0,0],wp);Q[w1]=Q['Chest']*sl(I,rel,.6);X[w2]=pl(w2,w1);Q[w2]=Q['Chest']*rel
        for d,k in(('A',1.),('B',.5),('C',0.)):S[f'Wing{d}1.{s}']=rv([0,q,0],wf*k)*rv([1,0,0],wc*.7);S[f'Wing{d}2.{s}']=rv([1,0,0],wc*1.3)*rv([0,0,q],wc*.5)
        th,sn,ft,to=[k+'.'+s for k in('Thigh','Shin','Foot','Toes')];X[th]=pl(th,'Hips');r=P[f'p{s}r'];yaw=R0*E3((0,0,r[1]));Q[to]=yaw*E3((r[0],r[2],0))*F0[s];X[to]=X['Root']+R0.apply(H[to]+[0,0,DZ[s]]+P['p'+s]);vo=P['vo'][0]
        if vo>1e-4:X[to]=X[to]*(1-vo)+vo*(X['Hips']+Q['Hips'].apply(H[to]-H['Hips']+P['p'+s]));Q[to]=sl(Q[to],Q['Hips']*E3((r[0],r[2],r[1])),vo)
        Q[ft]=yaw*E3((P['mm'][0],0,0))*yaw.inv()*Q[to];an=X[to]+Q[ft].apply(H[ft]-H[to])
        a_,b_=ln(th,sn),ln(sn,ft);u0=nz(H[ft]-H[th]);r0=H[sn]-H[th];u=nz(an-X[th]);pole=(swing(u0,u)*sl(I,Q['Hips'],.4)*yaw).apply(r0-u0*(r0@u0))+A([q*P['kn'][0],0,0]);kn,an2,er=ik(X[th],an,a_,b_,pole);err[s]=max(err.get(s,0),abs(er))
        Q[th]=Q['Hips']*swing(H[sn]-H[th],Q['Hips'].inv().apply(kn-X[th]));X[sn]=kn;Q[sn]=Q[th]*swing(H[ft]-H[sn],Q[th].inv().apply(an2-kn));X[ft]=an2
        if er>1e-4:X[to]=an2+Q[ft].apply(H[to]-H[ft])
    tb=sl(I,Q['Hips'].inv()*R0,.7)
    for i in range(NT):
        w=P['tw'][2*i:2*i+2];e=E3((P['tl'][0]*(1. if i<2 else .25)+P['tc'][0]*(i>2)+w[0],0,P['tl'][1]*(.9 if i<2 else .35)+P['tc'][1]*(i>2)+w[1]));S[f'Tail{i+1:02d}']=tb*e if i==0 else e   # tl[0]>0 ergue a cauda
    return Q,X,S
SEC=[(f'Wing{d}{k}.{s}',f'Wing2.{s}' if k==1 else f'Wing{d}1.{s}',24-5*(k-1),.45,.08,14) for s in 'LR' for d in 'ABC' for k in(1,2)]+[(f'Tail{i+1:02d}','Hips' if i==0 else f'Tail{i:02d}',17-.6*i,.50,.06,14) for i in range(NT)]
exec(open('/root/w/clipes_baby.py').read())
CL=desvia(CL,DV)
if os.environ.get('TESTE'):   # poses soltas para experimentar: lista de dicionarios, 12 quadros cada
    _p=[curve([(0,D2(**d)),(1,D2(**d))]) for d in eval(os.environ['TESTE'])];CL={'Idle':(lambda t:_p[min(int(t/12),len(_p)-1)](0),12*len(_p)-1,False)};ORDER=['Idle'];BND={'Idle':(None,None)}
if __name__=='__main__':
    if 'sem_fx' in sys.argv:
        esc=escudo(SH,SHY);H0=monta_fx((),esc,SHY)
        def fx(clip,f,Q,X):r={q:(H0[q],I,(.001,)*3) for q in H0};fx_escudo(r,H0,clip,f);return r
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
    if 'sem_fx' not in sys.argv:exec(open('/root/w/fx_baby.py').read())
    # o jogo interpola entre quadros: efeito escondido espera no lugar do quadro vizinho em que aparece, para nao piscar fora do lugar
    fx_cru=fx;_fx={}
    def fx(clip,f,Q,X):
        if clip not in _fx:
            L=[fx_cru(clip,i,*quadro(clip,i)) for i in range(CL[clip][1]+1)];vis=lambda i,b:0<=i<len(L) and max(L[i][b][2])>.0011;S_=[dict(r) for r in L]
            for i in range(len(L)):
                for b in L[i]:
                    if b!='fx_shield' and not vis(i,b):
                        k=i+1 if vis(i+1,b) else i-1 if vis(i-1,b) else None
                        if k is not None:S_[i][b]=(L[k][b][0],L[k][b][1],L[i][b][2])
            _fx[clip]=S_
        r=dict(_fx[clip][f]);p,q_,s_=r['fx_shield'];r['fx_shield']=(p+A([0,0,SHZ]),q_,s_);e=float(CL[clip][0](f)['bl'][0]);r['Belly']=(X['Belly'],Q['Belly'],(1+.75*e,1+1.*e,1+.6*e));return r
    for nm in ORDER:
        err.clear();[solve(CL[nm][0](f),f) for f in range(CL[nm][1]+1)];mn={}
        for f in range(0,CL[nm][1]+1,2):
            Q,X=quadro(nm,f)
            for g in set(dm):
                k=(X[g]+Q[g].apply(co[dm==g][::3]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],'perna fora do alcance',{k:round(float(v),4) for k,v in err.items()},'baixo',{k:v for k,v in mn.items() if v[0]<-.004})
    grava(CL,ORDER,quadro,fx,OUT)
    if 'sem_glb' not in sys.argv:exporta(OUT)
