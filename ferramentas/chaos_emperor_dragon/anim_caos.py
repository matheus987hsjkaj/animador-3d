# Chaos Emperor Dragon: rig.blend -> 7 clipes + efeitos. uso: python anim_caos.py SAIDA [sem_glb]
import sys;sys.path.insert(0,'/root/w')
import motor as m_;from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.41
sc,rg,o,H,T,PAR,BO=abre('caos/rig.blend','Chaos_Emperor_Dragon_Rig','Chaos_Emperor_Dragon')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
U=lambda x,y,z:A([x,-(z-.05),y])*1.65   # coordenada do glb original -> cena
GARG,BOCA=U(0,.4785,.290),U(0,.466,.335);EIXO=nz(BOCA-GARG)
# braco: (gira no proprio eixo, abaixa, leva para tras). asa: wu sobe, ws leva para tras, wp inclina (topo para a frente), wb dobra as pontas para tras, wc curva para baixo
BASE=dict(hp=(0,0,-.012),hr=(3,0,0),sp=(1,0,0),ch=(0,0,0),n=(-2,0,1),nt=(0,0,0),h=(4,0,3),j=(.62,),am=(0,),mx=(0,-2.2,.34),wu=(6,),ws=(24,),wp=(24,),wb=(3,),wc=(1,),
 aL=(0,34,-34),aR=(0,38,-26),eL=(0,-8,-52),eR=(0,-4,-60),gL=(0,-14,-6),gR=(0,-14,-6),fL=(10,),fR=(14,),sh=(0,0),
 pL=(0,0,0),pLr=(0,0),pR=(0,0,0),pRr=(0,0),mm=(0,),tl=(0,0),tc=(0,0),tw=(0,)*20,jb=(0,0),tr=(0,),rz=(0,))
import os
DV=json.load(open('desvio_caos.json')) if os.path.exists('desvio_caos.json') else {}
curve=fcurva(BASE);err={}
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    tr=P['tr'][0]*A([np.sin(t*2.6),np.sin(t*3.4+1)*.7,np.sin(t*2.1+2)*.8])
    Q['Hips']=E3(P['hr']);X['Hips']=X['Root']+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']+tr);X['Chest']=pl('Chest','Spine')
    q0=E3(P['h']+tr*1.6);qh=q0;am=P['am'][0]
    for it in range(4 if am>1e-3 else 1):
        if it or am>1e-3:
            m0=X['Head']+qh.apply(GARG-H['Head']) if it else A([0,-.45,.8]);qh=sl(q0,swing(EIXO,P['mx']-m0),am)
        pv='Chest'
        for i in range(1,6):
            b=f'Neck{i}';X[b]=pl(b,pv);Q[b]=sl(Q['Chest'],qh,[.10,.26,.46,.68,.88][i-1])*E3(P['n']*[.7,1,1,.7,.4][i-1]+P['nt']*[0,0,.6,1,1][i-1]);pv=b
        X['Head']=pl('Head',pv);Q['Head']=qh
    X['Jaw']=pl('Jaw','Head');Q['Jaw']=qh*E3((-(1-P['j'][0])*36,0,0))
    nk=sl(I,Q['Head'].inv()*Q['Neck3'],.55)
    for i in range(5):S[f'Mane{i+1}']=(sl(I,nk,.45) if i<2 else I)*E3((P['jb'][0]*(.5 if i<2 else 1),0,P['jb'][1]*(.5 if i<2 else 1)))
    for i,s in enumerate('LR'):
        q=1 if s=='L' else -1;mi=lambda v:E3((v[0],q*v[1],q*v[2]))
        sh,ua,fo,ha,fg,cl=[k+'.'+s for k in('Shoulder','UpperArm','Forearm','Hand','Fingers','Claws')]
        X[sh]=pl(sh,'Chest');Q[sh]=Q['Chest']*E3((0,-P['sh'][0]*q,-P['sh'][1]*q));X[ua]=pl(ua,sh);Q[ua]=Q[sh]*mi(P['a'+s]);X[fo]=pl(fo,ua);Q[fo]=Q[ua]*mi(P['e'+s]);X[ha]=pl(ha,fo);Q[ha]=Q[fo]*mi(P['g'+s]);c=P['f'+s][0];X[fg]=pl(fg,ha);Q[fg]=Q[ha]*mi((0,c,0));X[cl]=pl(cl,fg);Q[cl]=Q[fg]*mi((0,c*1.1,0))
        w1,w2=f'Wing1.{s}',f'Wing2.{s}';wu,ws,wp,wb,wc=[P[k][0] for k in('wu','ws','wp','wb','wc')];X[w1]=pl(w1,'Chest')
        Rz=lambda a:R.from_rotvec([0,0,np.radians(a)*q]);Ry=lambda a:R.from_rotvec([0,np.radians(a)*q,0]);Rx=lambda a:R.from_rotvec([np.radians(a),0,0])
        rel=Rz(ws)*Ry(-wu)*Rx(wp);Q[w1]=Q['Chest']*sl(I,rel,.55);X[w2]=pl(w2,w1);Q[w2]=Q['Chest']*rel*Rz(wb)*Ry(wc)
        for k in range(3,7):S[f'Wing{k}.{s}']=Rz(wb*[1,1,.9,.8][k-3])*Ry(wc)
        th,sn,ft,to=[k+'.'+s for k in('Thigh','Shin','Foot','Toes')];X[th]=pl(th,'Hips');yaw=E3((0,0,P[f'p{s}r'][1]));Q[to]=yaw*E3((P[f'p{s}r'][0],0,0));X[to]=X['Root']+H[to]+P['p'+s];Q[ft]=Q[to]*E3((P['mm'][0],0,0));an=X[to]+Q[ft].apply(H[ft]-H[to])
        a_,b_=ln(th,sn),ln(sn,ft);u0=nz(H[ft]-H[th]);r0=H[sn]-H[th];u=nz(an-X[th]);pole=(swing(u0,u)*sl(I,Q['Hips'],.4)*yaw).apply(r0-u0*(r0@u0));kn,an2,er=ik(X[th],an,a_,b_,pole);err[s]=max(err.get(s,0),abs(er))
        Q[th]=Q['Hips']*swing(H[sn]-H[th],Q['Hips'].inv().apply(kn-X[th]));X[sn]=kn;Q[sn]=Q[th]*swing(H[ft]-H[sn],Q[th].inv().apply(an2-kn));X[ft]=an2
        if er>1e-4:X[to]=an2+Q[ft].apply(H[to]-H[ft])
    tb=sl(I,Q['Hips'].inv(),.6)
    for i in range(10):
        w=P['tw'][2*i:2*i+2];e=E3((P['tl'][0]*(1. if i<2 else .25)+P['tc'][0]*(i>2)+w[0],0,P['tl'][1]*(.9 if i<2 else .35)+P['tc'][1]*(i>2)+w[1]));S[f'Tail{i+1:02d}']=tb*e if i==0 else e
    return Q,X,S
SEC=[(f'Wing{k}.{s}',f'Wing{k-1}.{s}',19-1.2*(k-3),.50,.10,15) for s in 'LR' for k in range(3,7)]+[(f'Tail{i+1:02d}','Hips' if i==0 else f'Tail{i:02d}',12-.4*i,.45,.12,24) for i in range(10)]+[(f'Mane{i+1}','Head' if i==0 else f'Mane{i}',15-1.3*i,.38,.30,[10,14,20,26,30][i]) for i in range(5)]
RJ={2:.075,3:.095,4:.125,5:.15}
def juba_fora(Q,X):  # a juba escorrega por fora do pescoco e das costas
    L=[X[k] for k in('Chest','Neck1','Neck2','Neck3','Neck4','Neck5')]
    for i in range(2,6):
        b=f'Mane{i}';p=f'Mane{i-1}'
        if i>2:X[b]=X[p]+Q[p].apply(H[b]-H[p])
        for _ in range(3):
            t=X[b]+Q[b].apply(T[b]-H[b]);bd=9
            for a,c in zip(L[:-1],L[1:]):
                d=c-a;u=np.clip((t-a)@d/(d@d),0,1);w=t-a-u*d;k=np.linalg.norm(w)
                if k<bd:bd,bw=k,w
            if bd>=RJ[i]:break
            q=swing(t-X[b],t+bw/bd*(RJ[i]-bd)-X[b])
            for j in range(i,6):Q[f'Mane{j}']=q*Q[f'Mane{j}']
exec(open('/root/w/clipes_caos.py').read())
CL=desvia(CL,DV)
exec(open('/root/w/fx_caos.py').read())
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    def quadro(nm,f):
        Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
        for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
        juba_fora(Q,X);return Q,X
    for nm in ORDER:
        err.clear();[solve(CL[nm][0](f),f) for f in range(CL[nm][1]+1)];mn={}
        for f in range(0,CL[nm][1]+1,2):
            Q,X=quadro(nm,f)
            for g in set(dm)-{'Toes.L','Toes.R','Foot.L','Foot.R'}:
                k=(X[g]+Q[g].apply(co[dm==g][::3]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],'perna fora do alcance',{k:round(float(v),4) for k,v in err.items()},'baixo',{k:v for k,v in mn.items() if v[0]<.004})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
