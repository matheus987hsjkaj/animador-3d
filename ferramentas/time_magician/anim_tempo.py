# Time Magician: rig.blend -> 7 clipes + efeitos. uso: python anim_tempo.py SAIDA [sem_glb]
import sys,os;sys.path.insert(0,'/root/w')
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.10
sc,rg,o,H,T,PAR,BO=abre('tempo/rig.blend','Time_Magician_Rig','Time_Magician')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
# cajado: direcao (ponta de baixo -> cabeca) e frente da cabeca
AX=co[dm=='Staff'];TOPO=AX[AX[:,2]>.66].mean(0);BICO=AX[AX[:,2].argmin()];D0=nz(TOPO-BICO);_n=A([0,-1.,0]);N0=nz(_n-D0*(_n@D0));PONTA=TOPO+D0*.08
R0=R.from_matrix(np.stack([cruz3(-N0,D0),-N0,D0],1))
def eul(q):e=q.as_matrix();p=np.degrees(np.arcsin(np.clip(e[2,1],-1,1)));y=np.degrees(np.arctan2(-e[0,1],e[1,1]));r=np.degrees(np.arctan2(-e[2,0],e[2,2]));return (p,r,y)
AW0=eul(R0);print('cajado em repouso (inclina, rola, gira)',np.round(AW0,1),'cabeca',TOPO.round(3))
def polo(a,b,c):u=nz(H[c]-H[a]);v=H[b]-H[a];return tuple(nz(v-u*(v@u)))
EL0,ER0=polo('UpperArm.L','Forearm.L','Hand.L'),polo('UpperArm.R','Forearm.R','Hand.R');print('polos',np.round(EL0,2),np.round(ER0,2))
WL0,WR0=tuple(H['Hand.L']),tuple(H['Hand.R']);EIXO=A([.028,.05,0])
DS={s:nz((T['Foot.'+s]-H['Foot.'+s])*[1,1,0]) for s in 'LR'}   # para onde cada sapato aponta
# hp quadril; hr/ch corpo; hd cabeca (relativa ao peito); f* pes (deslocamento) f*r (calcanhar sobe, gira); lf 0 = pes no chao, 1 = pes presos ao corpo
# wL/wR pulsos no espaco do peito; e* polo do cotovelo; aw cajado no mundo (inclina, rola, gira); gL mao esquerda; ca abas da capa (abre, fecha para a frente); gy giro do monstro inteiro
BASE=dict(hp=(0,0,0),hr=(0,0,0),ch=(0,0,0),hd=(0,0,0),fL=(0,0,0),fLr=(0,0),fR=(0,0,0),fRr=(0,0),lf=(0,),wL=WL0,eL=EL0,gL=(0,0,0),tL=(0,),wR=WR0,eR=ER0,aw=AW0,shr=(0,0),ca=(0,0),cg=(0,),rz=(0,),gy=(0,))
DV=json.load(open('/root/w/desvio_tempo.json')) if os.path.exists('/root/w/desvio_tempo.json') else {}
curve=fcurva(BASE);err={}
def nota(k,v):err[k]=max(err.get(k,-9),float(v))
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};root=X['Root'];pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    Q['Hips']=E3(P['hr']);X['Hips']=root+H['Hips']+P['hp'];Q['Chest']=Q['Hips']*E3(P['ch']);X['Chest']=pl('Chest','Hips');X['Head']=pl('Head','Chest');Q['Head']=Q['Chest'];S['Head']=E3(P['hd'])
    X['Collar']=pl('Collar','Chest');S['Collar']=E3((P['cg'][0],0,0))
    Rc=Q['Chest'];cs=lambda p:X['Chest']+Rc.apply(A(p)-H['Chest'])
    for s,w,e in(('L','wL','eL'),('R','wR','eR')):
        sh,ua,fo,ha,cv=[k+'.'+s for k in('Shoulder','UpperArm','Forearm','Hand','Elbow')];q=1 if s=='L' else -1
        Q[sh]=Rc*E3((0,-P['shr'][0 if s=='L' else 1]*q,0));X[sh]=pl(sh,'Chest');X[ua]=pl(ua,sh)
        el,wr,er=ik(X[ua],cs(P[w]),ln(ua,fo),ln(fo,ha),Rc.apply(P[e]));nota('mao'+s,er)
        g_=swing(H[fo]-H[ua],Q[sh].inv().apply(el-X[ua]));Q[ua]=Q[sh]*g_;X[fo]=el;Q[fo]=Q[ua]*swing(H[ha]-H[fo],Q[ua].inv().apply(wr-el));X[ha]=wr;ax=nz(H[ha]-H[fo])
        if s=='R':
            qm=E3(P['aw'])*R0.inv();tw=twist(Q[fo].inv()*qm,ax);Q[fo]=Q[fo]*R.from_rotvec(ax*tw*.6);Q[ha]=qm;nota('punho',np.degrees((Q[fo].inv()*qm).magnitude()));nota('giro',abs(np.degrees(tw)))
        else:tw=np.radians(P['tL'][0]);Q[fo]=Q[fo]*R.from_rotvec(ax*tw);Q[ha]=Q[fo]*E3(P['gL'])
        X[cv]=el;Q[cv]=sl(Q[ua],Q[fo],.5)
        for i in(1,2,3):k=(.30,.38,.32)[i-1];S[f'Cape{i}.'+s]=E3((P['ca'][1]*0,-P['ca'][0]*q*k,-P['ca'][1]*q*k))
    X['Staff']=pl('Staff','Hand.R');Q['Staff']=Q['Hand.R'];lf=P['lf'][0]
    for s in'LR':
        t_,ft=['%s.%s'%(k,s) for k in('Thigh','Foot')];f,fr=P['f'+s],P[f'f{s}r'];q=1 if s=='L' else -1;X[t_]=pl(t_,'Hips');yaw=E3((0,0,fr[1]));d=DS[s]
        Qf=yaw*R.from_rotvec(cruz3(d,[0,0,-1.])*np.radians(fr[0]));c0=H[ft]*[1,1,0];gp=lambda p:c0+yaw.apply(p-c0);bl=(c0+d*.17) if fr[0]>0 else (c0-d*.12);ank=root+f+gp(bl)+Qf.apply(H[ft]-bl)
        if lf>1e-4:pc=X['Hips']+Q['Hips'].apply(H[ft]-H['Hips']+A(f)*0);ank=ank*(1-lf)+pc*lf;Qf=sl(Qf,Q['Hips']*R.from_rotvec(cruz3(d,[0,0,-1.])*np.radians(fr[0])),lf)
        v0,v1=H[ft]-H[t_],Q['Hips'].inv().apply(ank-X[t_]);nota('perna+'+s,np.linalg.norm(v1)-np.linalg.norm(v0));nota('perna-'+s,np.linalg.norm(v0)-np.linalg.norm(v1));nota('lado'+s,np.linalg.norm(v1-v0))
        Q[t_]=Q['Hips']*sl(I,swing(v0,v1),.25);X[ft]=ank;Q[ft]=Qf;X['Toes.'+s]=pl('Toes.'+s,ft);S['Toes.'+s]=I
    a=np.radians(P['gy'][0])
    if abs(a)>1e-7:
        G=R.from_rotvec([0,0,a])
        for b in X:
            if b=='Root':continue
            X[b]=EIXO+G.apply(X[b]-EIXO)
            if b in Q:Q[b]=G*Q[b]
    return Q,X,S
SEC=[('Head','Chest',20,.36,.08,9),('Collar','Chest',17,.42,.10,10)]
for s in'LR':
    SEC+=[(f'Cape1.{s}','Chest',15,.45,.10,10),(f'Cape2.{s}',f'Cape1.{s}',13,.42,.15,18),(f'Cape3.{s}',f'Cape2.{s}',11,.40,.18,24),(f'Toes.{s}',f'Foot.{s}',22,.30,.08,16)]
exec(open('/root/w/clipes_tempo.py').read())
CL=desvia(CL,DV)
if os.path.exists('/root/w/fx_tempo.py') and not os.environ.get('SEMFX'):exec(open('/root/w/fx_tempo.py').read())
else:H0=monta_fx((),escudo(SH,SHY),SHY);fx=lambda c,f,Q,X:(lambda r:(fx_escudo(r,H0,c,f),r)[1])({'fx_shield':(H0['fx_shield'],I,(.001,)*3)})
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    def quadro(nm,f):
        Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
        for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
        return Q,X
    for nm in ORDER:
        err.clear();mn={}
        for f in range(CL[nm][1]+1):
            Q,X=quadro(nm,f)
            for g in sorted(set(dm)):
                k=(X[g]+Q[g].apply(co[dm==g][::2]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],{k:round(v,3) for k,v in err.items()},'alturas min',{k:v for k,v in mn.items() if v[0]<-.004})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
