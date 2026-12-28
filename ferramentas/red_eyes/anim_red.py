# Red-Eyes: rig.blend -> 7 clipes + efeitos. uso: python anim_red.py SAIDA [sem_glb] [sem_fx]
import sys,os,pickle;sys.path.insert(0,'/root/w')
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.27
sc,rg,o,H,T,PAR,BO=abre('red/rig.blend','Red_Eyes_Rig','Red_Eyes')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b]);MED=pickle.load(open('red/med.pkl','rb'))
U=lambda x,y,z:A([x-MED['OX'],y-MED['OY'],z])*MED['SC']   # coordenada do modelo original -> cena
FR,LAT=MED['FR'],MED['LAT'];AL=np.degrees(np.arctan2(-1,0)-np.arctan2(FR[1],FR[0]));RAL=R.from_rotvec([0,0,np.radians(AL)])   # a cabeca nasce virada: AL alinha com a frente
GARG,BICO,QUEIXO=U(-.072,-.246,.462),U(-.122,-.309,.432),U(-.101,-.287,.394);EIXO=nz((BICO+QUEIXO)/2-GARG)
FECHA=21.;NT=12
# hp quadril; hr/sp/ch tronco; n cada osso do pescoco; h cabeca (negativo ergue; 0 no giro = olhando para a frente); j boca (0 fechada, 1 como no modelo); am/mx mira a boca em mx
# vo altura do voo; gi giro do corpo inteiro no ar; ro e rp inclinam de lado e para a frente, vd desloca (x,y) (so mexem no Attack, com o Root parado)
# asa: wu sobe, ws leva para tras, wp inclina, wb dobra as pontas para tras, wc curva para baixo; dL/dR ajuste por lado
# braco/antebraco/mao: (inclina para a frente, abaixa, leva para tras), espelhado no lado direito; f fecha as garras
BASE=dict(hp=(0,0,-.004),hr=(1,0,0),sp=(0,0,0),ch=(-1,0,0),n=(-2,0,0),h=(-12,0,-7),j=(.55,),am=(0,),mx=(0,-2.3,.42),wu=(2,),ws=(4,),wp=(2,),wb=(2,),wc=(1,),dL=(0,0,0),dR=(0,0,0),
 aL=(0,0,0),aR=(0,0,0),eL=(0,0,0),eR=(0,0,0),gL=(0,0,0),gR=(0,0,0),fL=(0,),fR=(0,),
 pL=(0,0,0),pLr=(0,0),pR=(0,0,0),pRr=(0,0),mm=(0,),tl=(0,0),tc=(0,0),tw=(0,)*(2*NT),tr=(0,),rz=(0,),vo=(0,),gi=(0,),ro=(0,),rp=(0,),vd=(0,0))
DV=json.load(open('desvio_red.json')) if os.path.exists('desvio_red.json') else {}
curve=fcurva(BASE);err={}
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    tr=P['tr'][0]*A([np.sin(t*2.6),np.sin(t*3.4+1)*.7,np.sin(t*2.1+2)*.8])
    Q['Hips']=E3(P['hr']);X['Hips']=X['Root']+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']+tr);X['Chest']=pl('Chest','Spine')
    q0=E3(P['h']+tr*1.6)*RAL;qh=q0;am=P['am'][0]
    for it in range(6 if am>1e-3 else 1):
        if am>1e-3:
            m0=X['Head']+qh.apply(GARG-H['Head']) if it else A([0,-.4,.75]);qh=sl(q0,swing(q0.apply(EIXO),P['mx']-[0,0,P['vo'][0]]-m0)*q0,am)
        pv='Chest';nn=RAL.inv()*E3(P['n'])*RAL
        for i in range(1,6):
            b=f'Neck{i}';X[b]=pl(b,pv);Q[b]=sl(Q['Chest'],qh,[.10,.27,.46,.66,.86][i-1])*sl(I,nn,[.7,1,1,.8,.4][i-1]);pv=b
        X['Head']=pl('Head',pv);Q['Head']=qh
    X['Jaw']=pl('Jaw','Head');Q['Jaw']=qh*R.from_rotvec(LAT*np.radians(-(1-P['j'][0])*FECHA))
    for i,s in enumerate('LR'):
        q=1 if s=='L' else -1;mi=lambda v:E3((v[0],q*v[1],q*v[2]))
        ua,fo,ha,fg,cl=[k+'.'+s for k in('UpperArm','Forearm','Hand','Fingers','Claws')]
        X[ua]=pl(ua,'Chest');Q[ua]=Q['Chest']*mi(P['a'+s]);X[fo]=pl(fo,ua);Q[fo]=Q[ua]*mi(P['e'+s]);X[ha]=pl(ha,fo);Q[ha]=Q[fo]*mi(P['g'+s]);c=P['f'+s][0];X[fg]=pl(fg,ha);Q[fg]=Q[ha]*E3((-c,0,0));X[cl]=pl(cl,fg);Q[cl]=Q[fg]*E3((-c*.8,0,0))
        w1,w2=f'Wing1.{s}',f'Wing2.{s}';dd=P['d'+s];wu,ws,wp,wb,wc=[P[k][0] for k in('wu','ws','wp','wb','wc')];wu+=dd[0];ws+=dd[1];wp+=dd[2];X[w1]=pl(w1,'Chest')
        Rz=lambda a:R.from_rotvec([0,0,np.radians(a)*q]);Ry=lambda a:R.from_rotvec([0,np.radians(a)*q,0]);Rx=lambda a:R.from_rotvec([np.radians(a),0,0])
        rel=Rz(ws)*Ry(-wu)*Rx(wp);Q[w1]=Q['Chest']*sl(I,rel,.62);X[w2]=pl(w2,w1);Q[w2]=Q['Chest']*rel*Rz(wb*.6)*Ry(wc*.6)
        for k in(3,4,5):S[f'Wing{k}.{s}']=Rz(wb)*Ry(wc)
        th,sn,ft,to=[k+'.'+s for k in('Thigh','Shin','Foot','Toes')];X[th]=pl(th,'Hips');yaw=E3((0,0,P[f'p{s}r'][1]));Q[to]=yaw*E3((P[f'p{s}r'][0],0,0));X[to]=X['Root']+H[to]+P['p'+s];Q[ft]=Q[to]*E3((P['mm'][0],0,0));an=X[to]+Q[ft].apply(H[ft]-H[to])
        a_,b_=ln(th,sn),ln(sn,ft);u0=nz(H[ft]-H[th]);r0=H[sn]-H[th];u=nz(an-X[th]);pole=(swing(u0,u)*sl(I,Q['Hips'],.4)*yaw).apply(r0-u0*(r0@u0));kn,an2,er=ik(X[th],an,a_,b_,pole);err[s]=max(err.get(s,0),abs(er))
        Q[th]=Q['Hips']*swing(H[sn]-H[th],Q['Hips'].inv().apply(kn-X[th]));X[sn]=kn;Q[sn]=Q[th]*swing(H[ft]-H[sn],Q[th].inv().apply(an2-kn));X[ft]=an2
        if er>1e-4:X[to]=an2+Q[ft].apply(H[to]-H[ft])
    tb=sl(I,Q['Hips'].inv(),.8)   # a cauda resiste ao giro do quadril
    for i in range(NT):
        w=P['tw'][2*i:2*i+2];e=E3((P['tl'][0]*(1. if i<3 else .25)+P['tc'][0]*(i>3)+w[0],0,P['tl'][1]*(.9 if i<3 else .35)+P['tc'][1]*(i>3)+w[1]));S[f'Tail{i+1:02d}']=tb*e if i==0 else e
    if abs(P['vo'][0])+abs(P['gi'][0])+abs(P['ro'][0])+abs(P['rp'][0])>1e-6:   # voo: leva o corpo inteiro, menos o Root
        V=E3((0,0,P['gi'][0]))*E3((P['rp'][0],P['ro'][0],0));C=H['Hips']
        for b in X:
            if b!='Root':X[b]=C+V.apply(X[b]-C)+[*P['vd'],P['vo'][0]];Q[b]=V*Q[b]
    return Q,X,S
SEC=[(f'Wing{k}.{s}',f'Wing{k-1}.{s}',19-1.5*(k-3),.50,.10,9) for s in 'LR' for k in range(3,6)]+[(f'Tail{i+1:02d}','Hips' if i==0 else f'Tail{i:02d}',14-.45*i,.60,.035,9) for i in range(NT)]
SEC_A=[(*q[:5],6) if q[0][:4]=='Wing' else (*q[:2],23-.5*int(q[0][4:]),.36,.035,18) for q in SEC]   # no ataque a cauda fica solta: atrasa no giro, chicoteia e passa do ponto
exec(open('/root/w/clipes_red.py').read())
CL=desvia(CL,DV)
if __name__=='__main__':
    if 'sem_fx' in sys.argv:
        esc=escudo(SH,SHY);H0=monta_fx((),esc,SHY)
        def fx(clip,f,Q,X):r={q:(H0[q],I,(.001,)*3) for q in H0};fx_escudo(r,H0,clip,f);return r
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC_A if nm=='Attack' else SEC,*l)
    _q={}
    def quadro(nm,f):
        if (nm,f) not in _q:
            Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
            for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
            _q[nm,f]=(Q,X)
        return _q[nm,f]
    if 'sem_fx' not in sys.argv:exec(open('/root/w/fx_red.py').read())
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
        return _fx[clip][f]
    for nm in ORDER:
        err.clear();[solve(CL[nm][0](f),f) for f in range(CL[nm][1]+1)];mn={}
        for f in range(0,CL[nm][1]+1,2):
            Q,X=quadro(nm,f)
            for g in set(dm):
                k=(X[g]+Q[g].apply(co[dm==g][::3]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],'perna fora do alcance',{k:round(float(v),4) for k,v in err.items()},'baixo',{k:v for k,v in mn.items() if v[0]<-.002})
    grava(CL,ORDER,quadro,fx,OUT)
    if 'sem_glb' not in sys.argv:exporta(OUT)
