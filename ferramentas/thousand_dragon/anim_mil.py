# Thousand Dragon: rig.blend -> 7 clipes + efeitos. uso (de /root/w): python T/anim_mil.py SAIDA [sem_glb] [sem_fx]
import sys,os;sys.path.insert(0,'/root/w');AQ=os.path.dirname(os.path.abspath(__file__))
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.06
sc,rg,o,H,T,PAR,BO=abre('mil/rig.blend','Thousand_Dragon_Rig','Thousand_Dragon')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b]);NT=12
NAR={'L':A([.0157,-.2655,.790]),'R':A([-.0157,-.2655,.790])};NARIZ=A([0,-.262,.790]);EIXO=nz([0,-.92,-.39])   # narinas e a direcao em que sopram
# hp quadril; hr/sp/ch tronco; n cada osso do pescoco; h cabeca no mundo (negativo ergue); j boca (0 como no modelo, 1 aberta 16 graus); am/mx mira o focinho no ponto mx
# asa: wu ergue (negativo abre para fora e para baixo), ws leva para tras, wp inclina o topo para a frente, wb dobra a membrana para tras; dL/dR somam por lado
# braco a=(para a frente, abaixa, para tras, torce para dentro); e=quanto o cotovelo dobra no eixo natural; g mao; f fecha as garras
BASE=dict(hp=(0,0,-.006),hr=(2,0,0),sp=(0,0,0),ch=(0,0,0),n=(0,0,0),h=(0,0,0),j=(0,),am=(0,),mx=(0,-2.3,.42),wu=(-6,),ws=(6,),wp=(0,),wb=(0,),dL=(0,0,0),dR=(0,0,0),
 aL=(0,4,0,0),aR=(0,4,0,0),eL=(6,),eR=(6,),gL=(0,0,0),gR=(0,0,0),fL=(4,),fR=(4,),pL=(0,0,0),pR=(0,0,0),pLr=(0,0),pRr=(0,0),mm=(0,),tl=(0,0),tc=(0,0),tw=(0,)*(2*NT),tr=(0,),rz=(0,))
curve=fcurva(BASE);err={}
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    tr=P['tr'][0]*A([np.sin(t*2.6),np.sin(t*3.4+1)*.7,np.sin(t*2.1+2)*.8])
    Q['Hips']=E3(P['hr']);X['Hips']=X['Root']+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']+tr*.5);X['Chest']=pl('Chest','Spine')
    q0=E3(P['h']+tr);qh=q0;am=P['am'][0]
    for it in range(5 if am>1e-3 else 1):
        if am>1e-3:
            m0=X['Head']+qh.apply(NARIZ-H['Head']) if it else A([0,-.35,.75]);qh=sl(q0,swing(EIXO,P['mx']-m0),am)
        pv='Chest'
        for i in range(1,5):
            b=f'Neck{i}';X[b]=pl(b,pv);Q[b]=sl(Q['Chest'],qh,[.18,.40,.62,.84][i-1])*E3(P['n']);pv=b
        X['Head']=pl('Head',pv);Q['Head']=qh
    X['Jaw']=pl('Jaw','Head');Q['Jaw']=qh*E3((P['j'][0]*16,0,0))
    for s in 'LR':
        q=1 if s=='L' else -1;mi=lambda v:E3((v[0],q*v[1],q*v[2]))
        ua,fo,ha,fg,cl=[k+'.'+s for k in('UpperArm','Forearm','Hand','Fingers','Claws')];d=nz(H[fo]-H[ua]);v=P['a'+s]
        X[ua]=pl(ua,'Chest');Q[ua]=Q['Chest']*mi(v[:3])*R.from_rotvec(d*np.radians(v[3])*q);X[fo]=pl(fo,ua);Q[fo]=Q[ua]*R.from_rotvec(nz(np.cross(d,nz(H[ha]-H[fo])))*np.radians(P['e'+s][0]))
        X[ha]=pl(ha,fo);Q[ha]=Q[fo]*mi(P['g'+s]);c=P['f'+s][0];ax=nz(np.cross(nz(H[fg]-H[ha]),nz(T[cl]-H[cl]))) if 0 else A([1.,0,0]);X[fg]=pl(fg,ha);Q[fg]=Q[ha]*R.from_rotvec(-ax*np.radians(-c));X[cl]=pl(cl,fg);Q[cl]=Q[fg]*R.from_rotvec(ax*np.radians(c*.4))
        w1=f'Wing1.{s}';dd=P['d'+s];wu,ws,wp,wb=[P[k][0] for k in('wu','ws','wp','wb')];wu+=dd[0];ws+=dd[1];wp+=dd[2];X[w1]=pl(w1,'Chest')
        Q[w1]=Q['Chest']*R.from_rotvec([0,0,np.radians(ws)*q])*R.from_rotvec([0,np.radians(-wu)*q,0])*R.from_rotvec([np.radians(wp),0,0])
        axw=nz(T[w1]-H[w1])
        for k in(2,3,4):S[f'Wing{k}.{s}']=R.from_rotvec(axw*np.radians(wb)*q)
        th,sn,ft,to=[k+'.'+s for k in('Thigh','Shin','Foot','Toes')];X[th]=pl(th,'Hips');yaw=E3((0,0,P[f'p{s}r'][1]*q));Q[to]=yaw*E3((P[f'p{s}r'][0],0,0));X[to]=X['Root']+H[to]+P['p'+s]*[q,1,1];Q[ft]=Q[to]*E3((P['mm'][0],0,0));an=X[to]+Q[ft].apply(H[ft]-H[to])
        a_,b_=ln(th,sn),ln(sn,ft);u0=nz(H[ft]-H[th]);r0=H[sn]-H[th];u=nz(an-X[th]);pole=(swing(u0,u)*sl(I,Q['Hips'],.4)*yaw).apply(r0-u0*(r0@u0));kn,an2,er=ik(X[th],an,a_,b_,pole);err[s]=max(err.get(s,0),abs(er))
        Q[th]=Q['Hips']*swing(H[sn]-H[th],Q['Hips'].inv().apply(kn-X[th]));X[sn]=kn;Q[sn]=Q[th]*swing(H[ft]-H[sn],Q[th].inv().apply(an2-kn));X[ft]=an2
        if er>1e-4:X[to]=an2+Q[ft].apply(H[to]-H[ft])
    tb=sl(I,Q['Hips'].inv(),.8)
    for i in range(NT):
        w=P['tw'][2*i:2*i+2];e=E3((P['tl'][0]*(1. if i<3 else .2)+P['tc'][0]*(i>4)+w[0],0,P['tl'][1]*(1. if i<4 else .4)+P['tc'][1]*(i>4)+w[1]));S[f'Tail{i+1:02d}']=tb*e if i==0 else e
    return Q,X,S
SEC=[(f'Wing{k}.{s}',f'Wing{k-1}.{s}',17-1.5*(k-2),.50,.10,13) for s in 'LR' for k in(2,3,4)]+[(f'Tail{i+1:02d}','Hips' if i==0 else f'Tail{i:02d}',14-.45*i,.60,.030,8) for i in range(NT)]
exec(open(AQ+'/clipes_mil.py').read())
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
    if 'sem_fx' not in sys.argv:exec(open(AQ+'/fx_mil.py').read())
    # o jogo interpola entre quadros: efeito escondido espera no lugar do quadro vizinho em que aparece, para nao piscar fora do lugar
    fx_cru=fx;_fx={}
    def fx(clip,f,Q,X):
        if clip not in _fx:
            L=[fx_cru(clip,i,*quadro(clip,i)) for i in range(CL[clip][1]+1)];S_=[dict(r) for r in L]
            for b in L[0]:
                if b=='fx_shield':continue
                v=[i for i in range(len(L)) if max(L[i][b][2])>.0011]
                if v:
                    for i in range(len(L)):
                        if i not in v:k=min(v,key=lambda j:(abs(j-i),-j));S_[i][b]=(L[k][b][0],L[k][b][1],L[i][b][2])
            _fx[clip]=S_
        return _fx[clip][f]
    for nm in ORDER:
        err.clear();[solve(CL[nm][0](f),f) for f in range(CL[nm][1]+1)];mn={}
        for f in range(0,CL[nm][1]+1,2):
            Q,X=quadro(nm,f)
            for g in set(dm):
                k=(X[g]+Q[g].apply(co[dm==g][::2]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],'perna fora do alcance',{k:round(float(v),4) for k,v in err.items()},'baixo',{str(k):v for k,v in mn.items() if v[0]<-.004})
    grava(CL,ORDER,quadro,fx,OUT)
    if 'sem_glb' not in sys.argv:exporta(OUT)
