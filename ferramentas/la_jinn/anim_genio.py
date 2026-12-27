# La Jinn: rig.blend -> 7 clipes + efeitos. uso: python anim_genio.py SAIDA [sem_glb]
import sys,os;sys.path.insert(0,'/root/w')
import motor as m_;from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.20
sc,rg,o,H,T,PAR,BO=abre('genio/rig.blend','La_Jinn_Rig','La_Jinn')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
U=lambda x,y,z:A([x-.03,-z,y])   # coordenada do modelo -> cena
GARG,BOCA=U(.040,.640,.315),U(.040,.634,.365);EIXO=nz(BOCA-GARG)
# wL/wR: punho em relacao ao repouso (x lado, -y frente, z cima), no espaco do peito. pL/pR: puxa o cotovelo. gL/gR: gira a mao. lv: quanto a cauda ondula
BASE=dict(hp=(0,0,.030),hr=(0,0,0),sp=(0,0,0),ch=(0,0,0),n=(0,0,0),h=(0,0,0),j=(0,),am=(0,),mx=(0,-2.2,.34),wL=(0,0,0),wR=(0,0,0),pL=(0,0,0),pR=(0,0,0),gL=(0,0,0),gR=(0,0,0),sL=(0,0,0),sR=(0,0,0),
 tb=(0,0),tw=(0,)*20,bg=(0,0),pf=(0,0),tr=(0,),rz=(0,))
DV=json.load(open('desvio_genio.json')) if os.path.exists('desvio_genio.json') else {}
curve=fcurva(BASE);err={}
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    tr=P['tr'][0]*A([np.sin(t*2.6),np.sin(t*3.4+1)*.7,np.sin(t*2.1+2)*.8])
    Q['Hips']=E3(P['hr']);X['Hips']=X['Root']+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']+tr);X['Chest']=pl('Chest','Spine')
    q0=Q['Chest']*E3(P['h']+P['n']+tr*1.6);qh=q0;am=P['am'][0]
    for it in range(4 if am>1e-3 else 1):
        if am>1e-3:
            m0=X['Head']+qh.apply(GARG-H['Head']) if it else A([0,-.32,.7]);qh=sl(q0,swing(EIXO,P['mx']-m0),am)
        for i,k in((1,.30),(2,.68)):b=f'Neck{i}';p='Chest' if i==1 else 'Neck1';X[b]=pl(b,p);Q[b]=sl(Q['Chest'],qh,k)
        X['Head']=pl('Head','Neck2');Q['Head']=qh
    X['Jaw']=pl('Jaw','Head');Q['Jaw']=qh*E3((P['j'][0]*24,0,0))
    qt=sl(I,qh.inv(),.75)   # bigode pende para baixo
    for s in 'LR':
        q=1 if s=='L' else -1
        for i in(1,2,3):b=f'Beard{i}.{s}';S[b]=(qt if i==1 else I)*E3((P['bg'][0]*(1 if i==1 else .6),q*P['bg'][1]*(1 if i==1 else .6),0))
        sh,ua,fo,ha=[k+'.'+s for k in('Shoulder','UpperArm','Forearm','Hand')]
        X[sh]=pl(sh,'Chest');Q[sh]=Q['Chest']*E3(P['s'+s]);X[ua]=pl(ua,sh);d=Q['Chest'].inv();loc=lambda v:X['Chest']+Q['Chest'].apply(v-H['Chest'])
        w=loc(H[ha]+P['w'+s]);a_,b_=ln(ua,fo),ln(fo,ha);u0=nz(H[ha]-H[ua]);r0=H[fo]-H[ua];u=nz(d.apply(w-X[ua]));po=swing(u0,u).apply(r0-u0*(r0@u0));po=nz(nz(po)+P['p'+s]);kn,w2,er=ik(X[ua],w,a_,b_,nz(Q['Chest'].apply(po)));err[s]=max(err.get(s,0),abs(er))
        # rotacao minima, com o giro proprio seguindo o plano do cotovelo
        def quadro_(u,v):u=nz(u);k=nz(cruz3(u,v));return np.stack([u,k,cruz3(u,k)],1)
        n0=cruz3(H[fo]-H[ua],H[ha]-H[fo]);n1=cruz3(kn-X[ua],w2-kn);fr=lambda u,n:np.stack([nz(u),nz(n-nz(u)*(n@nz(u))),cruz3(nz(u),nz(n-nz(u)*(n@nz(u))))],1)
        rot_=lambda u0,u1:R.from_matrix((fr(u1,n1)@fr(u0,n0).T).tolist())
        Q[ua]=rot_(H[fo]-H[ua],kn-X[ua]);X[fo]=kn;Q[fo]=rot_(H[ha]-H[fo],w2-kn);X[ha]=w2;Q[ha]=Q[fo]*E3(P['g'+s])
    tb=sl(I,E3((P['hr'][0],P['hr'][1],0)).inv(),.55)
    for i in range(10):
        w=P['tw'][2*i:2*i+2];e=E3((P['tb'][0]*(1. if i<3 else .2)+w[0],0,P['tb'][1]*(1. if i<3 else .2)+w[1]));S[f'Tail{i+1:02d}']=tb*e if i==0 else e
    X['Puff1']=pl('Puff1','Shoulder.L');Q['Puff1']=Q['Shoulder.L']*E3((P['pf'][0],P['pf'][1],0));S['Puff2']=I
    return Q,X,S
SEC=[(f'Tail{i+1:02d}','Hips' if i==0 else f'Tail{i:02d}',13-.45*i,.48,.10,18) for i in range(10)]+[(f'Beard{i}.{s}','Head' if i==1 else f'Beard{i-1}.{s}',15-1.5*i,.34,.30,[0,34,26,28][i]) for s in 'LR' for i in(1,2,3)]+[('Puff2','Puff1',16,.4,.25,14)]
exec(open('/root/w/clipes_genio.py').read())
CL=desvia(CL,DV)
exec(open('/root/w/fx_genio.py').read())
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    TI={f'Tail{i:02d}':co[dm==f'Tail{i:02d}'] for i in range(1,11)}
    def quadro(nm,f):
        Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
        for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
        lo=min((X[b]+Q[b].apply(v-H[b]))[:,2].min() for b,v in TI.items() if len(v))-X['Root'][2]
        if lo<.004 and nm not in('Destroy','Summon'):
            for b in X:
                if b!='Root':X[b]=X[b]+[0,0,.004-lo]
        return Q,X
    for nm in ORDER:
        err.clear();[solve(CL[nm][0](f),f) for f in range(CL[nm][1]+1)];mn={}
        for f in range(0,CL[nm][1]+1,3):
            Q,X=quadro(nm,f)
            for g in set(dm):
                k=(X[g]+Q[g].apply(co[dm==g][::3]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],'braco fora do alcance',{k:round(float(v),3) for k,v in err.items()},'baixo',{k:v for k,v in mn.items() if v[0]<.003})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
