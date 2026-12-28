# Versago the Destroyer: rig.blend -> 7 clipes + efeitos. uso: python anim_versago.py SAIDA [sem_glb]
import sys,os;sys.path.insert(0,'/root/w')
from motor import *
NM='Versago_the_Destroyer';OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.22
sc,rg,o,H,T,PAR,BO=abre('/root/w/versago/rig.blend',NM+'_Rig',NM)
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b]);SG={'L':1.,'R':-1.}
def perp(u,v):u=nz(u);return nz(v-u*(v@u))
def quadro3(u,p):u=nz(u);n=nz(cruz3(u,p));return np.stack([u,n,cruz3(u,n)],1)
def leva(u0,p0,u1,p1):return R.from_matrix((quadro3(u1,p1)@quadro3(u0,p0).T).tolist())   # leva o eixo u0 (com o lado p0) para u1 (lado p1)
G={}
for s in 'LR':
    P0=H['Sail1.'+s];M0=T['Sail1.'+s];W0=H['Sail2.'+s];G[s]=dict(P0=P0,M0=M0,W0=W0,a=np.linalg.norm(M0-P0),b=np.linalg.norm(M0-W0),pv=perp(W0-P0,M0-P0),pe=perp(W0-H['UpperArm.'+s],H['Forearm.'+s]-H['UpperArm.'+s]),rd=nz(A([-SG[s]*.045,.017,.25])))
    f=[]
    for i in range(1,5):
        t=T[f'Finger{i}.{s}']-H[f'Finger{i}.{s}'];c=T['Hand.'+s]-T[f'Finger{i}.{s}'];f.append(nz(cruz3(t,c)))
    G[s]['fx']=f;print(s,'vela',round(G[s]['a'],3),round(G[s]['b'],3),'ponta-pulso',round(np.linalg.norm(P0-W0),3),'braco',round(ln('UpperArm.'+s,'Forearm.'+s),3),round(ln('Forearm.'+s,'Hand.'+s),3),'ombro-pulso',round(np.linalg.norm(H['UpperArm.'+s]-W0),3))
# canais dos dois lados escritos como se fossem o lado L; o lado R e o espelho.
# a* asa (sobe, vem para a frente, inclina); b* painel de tras (abre, ponta, cai para a frente); w* pulso em relacao ao repouso, no espaco do peito; e* puxa o cotovelo; v* empurra a dobra da vela; g* mao (inclina, rola, gira) no espaco do peito; c* garras (fecha); hd cabeca no mundo
BASE=dict(hp=(0,0,.030),hr=(0,0,0),sp=(0,0,0),ch=(0,0,0),hd=(0,0,0),aL=(0,0,0),aR=(0,0,0),bL=(0,0,0),bR=(0,0,0),wL=(0,0,0),wR=(0,0,0),eL=(0,0,0),eR=(0,0,0),gL=(0,0,0),gR=(0,0,0),vL=(0,0,0),vR=(0,0,0),cL=(0,),cR=(0,),rz=(0,),vt=(1,),bd=(0,0),pd=(.75,))
curve=fcurva(BASE);err={}
esp=lambda v,s:A(v)*[SG[s],1,1]
FA=['BandF','BandB'];RG=[(f'Rag{i}a',f'Rag{i}b') for i in range(1,7)]
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    Q['Hips']=E3(P['hr']);X['Hips']=X['Root']+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']);X['Chest']=pl('Chest','Spine')
    hw=E3(P['hd']);Q['Neck']=sl(Q['Chest'],hw,.5);X['Neck']=pl('Neck','Chest');Q['Head']=hw;X['Head']=pl('Head','Neck');S['Hair']=I
    Rc=Q['Chest'];cs=lambda p:X['Chest']+Rc.apply(p-H['Chest'])
    for s in 'LR':
        q=SG[s];g=G[s];k=lambda b:b+'.'+s
        sh,ua,fo,ha=[k(b) for b in('Shoulder','UpperArm','Forearm','Hand')];w=cs(g['W0']+esp(P['w'+s],s));up=float(P['a'+s][0])
        Q[sh]=Rc*R.from_rotvec([0,-q*np.radians(np.clip(P['w'+s][2]*45,-6,14)),0]);X[sh]=pl(sh,'Chest');X[ua]=pl(ua,sh)
        pe=Rc.apply(nz(g['pe']+esp(P['e'+s],s)));el,wr,er=ik(X[ua],w,ln(ua,fo),ln(fo,ha),pe);err['mao'+s]=max(err.get('mao'+s,0),er)
        a0,a1=H[fo]-H[ua],H[ha]-H[fo];p0=g['pe'];pn=perp(wr-X[ua],pe)
        Q[ua]=leva(a0,p0,el-X[ua],pn);X[fo]=el;Q[fo]=leva(a1,p0,wr-el,pn);X[ha]=wr
        gg=P['g'+s];Q[ha]=Rc*E3((gg[0],gg[1]*q,gg[2]*q))
        # asa: giro pedido, e mais o que faltar para a vela alcancar o pulso
        a=np.radians(P['a'+s]);w1=k('Wing1');X[w1]=pl(w1,'Chest');Qa=Rc*R.from_rotvec([0,0,-q*a[1]])*R.from_rotvec([0,-q*a[0],0])*R.from_rotvec([a[2],0,0]);v0=g['P0']-H[w1];lim=(g['a']+g['b'])*.985
        ext=0
        for _ in range(40):
            p=X[w1]+Qa.apply(v0);d=np.linalg.norm(p-wr)
            if d<=lim:break
            st=min(.05,(d-lim)/max(np.linalg.norm(v0),1e-3)*1.02+1e-4);ax=cruz3(p-X[w1],wr-X[w1]);Qa=R.from_rotvec(nz(ax)*st)*Qa;ext+=st
        err['asa_extra'+s]=max(err.get('asa_extra'+s,0),np.degrees(ext));Q[w1]=Qa;p=X[w1]+Qa.apply(v0)
        pv=Qa.apply(g['pv'])*.5+Rc.apply(g['pv']*.5+esp(P['v'+s],s));md,wq,er=ik(p,wr,g['a'],g['b'],pv);err['vela'+s]=max(err.get('vela'+s,0),abs(er));pn=perp(wr-p,pv);l0=g['pv']
        X[k('Sail1')]=p;Q[k('Sail1')]=leva(g['M0']-g['P0'],l0,md-p,pn);X[k('Sail2')]=wr;Q[k('Sail2')]=leva(g['W0']-g['M0'],l0,wr-md,pn)
        b=np.radians(P['b'+s]);X[k('Wing2')]=pl(k('Wing2'),w1);Q[k('Wing2')]=Qa*R.from_rotvec([b[2],0,0])*R.from_rotvec(g['rd']*(-q*b[0]));S[k('Wing3')]=R.from_rotvec(g['rd']*(-q*b[1]))
        for i in range(4):
            f=f'Finger{i+1}.{s}';X[f]=pl(f,ha);Q[f]=Q[ha]*R.from_rotvec(g['fx'][i]*np.radians(P['c'+s][0]*(1,1,1,.8)[i]))
    # panos: pendem para baixo e ondulam da base para a ponta
    per=N if N in(60,90,120) else 60;v=float(P['vt'][0]);pend=sl(I,Q['Hips'].inv(),float(P['pd'][0]));wv=lambda ph,m=1:np.sin(2*pi*t*m/per-ph)
    for a_ in FA:
        for s in 'LR':
            q=SG[s];f=1 if a_=='BandF' else -1
            for i in range(3):
                ph=i*.95+(0 if s=='L' else 1.3)+(0 if f>0 else 2.1);amp=v*(2.4+2.2*i);S[f'{a_}{i+1}.{s}']=(pend if i==0 else I)*E3((P['bd'][0]*(1,.6,.4)[i]*-f+amp*wv(ph),q*P['bd'][1]*(1,.6,.4)[i]*-1+amp*.55*wv(ph+.8),amp*.6*wv(ph+1.4)))
    for i,(ra,rb) in enumerate(RG):
        ph=i*1.05;S[ra]=pend*E3((v*2.6*wv(ph),v*2.2*wv(ph+.9),0));S[rb]=E3((v*5*wv(ph+1.1),v*3.6*wv(ph+1.9),0))
    return Q,X,S
SEC=[('Hair','Head',17,.38,.22,16),('Wing3.L','Wing2.L',13,.45,.10,20),('Wing3.R','Wing2.R',13,.45,.10,20)]
for a_ in FA:
    for s in 'LR':
        for i in range(3):SEC.append((f'{a_}{i+1}.{s}','Hips' if i==0 else f'{a_}{i}.{s}',(13,12,11)[i],.42,(.12,.18,.22)[i],(16,24,28)[i]))
for ra,rb in RG:SEC+=[(ra,'Hips',14,.42,.10,14),(rb,ra,12,.42,.18,24)]
exec(open('/root/w/clipes_versago.py').read())
if not os.environ.get('SEMFX'):exec(open('/root/w/fx_versago.py').read())
def prepara():
    global SEC_F;SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
def quadro(nm,f):
    Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
    z0=X['Root'][2]+.022
    for b,p,*_ in SEC:
        X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
        if b[:4]=='Band' or b[:3]=='Rag':   # pano que passaria do chao deita nele
            d=Q[b].apply(T[b]-H[b]);zt=X[b][2]+d[2]
            if zt<z0:
                L_=np.linalg.norm(d);nz_=np.clip((z0-X[b][2])/L_,-.98,.98);h=d*[1,1,0];hn=np.linalg.norm(h);h=h/hn if hn>.02 else A([0,1.,0]);Q[b]=swing(d,h*np.sqrt(1-nz_**2)+A([0,0,nz_]))*Q[b]
    return Q,X
if __name__=='__main__':
    prepara();PV={g:co[dm==g][::2] for g in set(dm)}
    for nm in ORDER:
        err.clear();mn={}
        for f in range(CL[nm][1]+1):
            Q,X=quadro(nm,f)
            for g,v in PV.items():
                k=(X[g]+Q[g].apply(v-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],{k:round(float(v),3) for k,v in err.items()},'abaixo do chao',{k:v for k,v in mn.items() if v[0]<-.004})
    grava(CL,ORDER,quadro,fx if not os.environ.get('SEMFX') else (lambda *a:{}),OUT)
    if len(sys.argv)<3:exporta(OUT)
