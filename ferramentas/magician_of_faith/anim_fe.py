# Magician of Faith: rig.blend -> 7 clipes + efeitos. uso: python anim_fe.py SAIDA [sem_glb]
import sys,os;sys.path.insert(0,'/root/w')
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.12
sc,rg,o,H,T,PAR,BO=abre('fe/rig.blend','Magician_of_Faith_Rig','Magician_of_Faith')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
AX=co[dm=='Staff'];LUA=AX[AX[:,2]>.81];LUA=(LUA.min(0)+LUA.max(0))/2;_b=AX[AX[:,2]<.06].mean(0);_t=AX[(AX[:,2]>.70)&(AX[:,2]<.76)].mean(0);D0=nz(_t-_b);_n=A([0,-1.,0]);N0=nz(_n-D0*(_n@D0))
R0=R.from_matrix(np.stack([cruz3(-N0,D0),-N0,D0],1))
def eul(q):e=q.as_matrix();return (np.degrees(np.arcsin(np.clip(e[2,1],-1,1))),np.degrees(np.arctan2(-e[2,0],e[2,2])),np.degrees(np.arctan2(-e[0,1],e[1,1])))
AW0=eul(R0);print('cajado em repouso',np.round(AW0,1),'centro da lua',LUA.round(3))
def polo(a,b,c):u=nz(H[c]-H[a]);v=H[b]-H[a];return tuple(nz(v-u*(v@u)))
EL0,ER0=polo('UpperArm.L','Forearm.L','Hand.L'),polo('UpperArm.R','Forearm.R','Hand.R')
WL0,WR0=tuple(H['Hand.L']),tuple(H['Hand.R']+A([-.020,-.004,.003]));EIXO=A([H['Hips'][0],H['Hips'][1],0]);CX=H['Hips'][0]
BICO=_b-D0*.04;PTAS=[AX[AX[:,2].argmin()],AX[AX[:,2].argmax()],LUA+A([.05,-.03,0]),LUA-A([.045,-.03,0])]
FP={s:co[dm=='Foot.'+s][::3]-H['Foot.'+s] for s in 'LR'}
DS={s:nz((T['Foot.'+s]-H['Foot.'+s])*[1,1,0]) for s in 'LR'}
PISO=.022;NC=8;SKB=[H[f'Skirt{i}a'] for i in range(NC)];SKT=[T[f'Skirt{i}b'] for i in range(NC)];SKU=[nz((T[f'Skirt{i}b']-EIXO)*[1,1,0]) for i in range(NC)];SKL=[float(np.clip((T[f'Skirt{i}b'][0]-CX)/.20+.5,0,1)) for i in range(NC)]
# hp quadril; hr/ch corpo (ch dividido entre Spine e Chest); hd cabeca; f* pes; f*r (calcanhar sobe, gira); lf 1 = pes presos ao corpo (queda)
# wL/wR pulsos no espaco do peito; pl 1 = mao esquerda parada no mundo, cajado fincado; aw cajado no mundo; gR mao direita; gy giro do corpo todo; ab saia abre; wv brisa
BASE=dict(hp=(0,0,0),hr=(0,0,0),ch=(0,0,0),hd=(0,0,0),fL=(0,0,0),fLr=(0,0),fR=(0,0,0),fRr=(0,0),lf=(0,),wL=WL0,eL=EL0,pl=(1,),aw=AW0,wR=WR0,eR=ER0,gR=(0,0,0),shr=(0,0),rz=(0,),gy=(0,),ab=(0,),wv=(1,))
DV=json.load(open('/root/w/desvio_fe.json')) if os.path.exists('/root/w/desvio_fe.json') else {}
ENC=[1.]*NC;curve=fcurva(BASE);err={}
def nota(k,v):err[k]=max(err.get(k,-9),float(v))
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};root=X['Root'];pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p]);ch=A(P['ch'],float);hd=A(P['hd'],float);lf=P['lf'][0]
    Q['Hips']=E3(P['hr']);X['Hips']=root+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(ch*.45);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(ch*.55);X['Chest']=pl('Chest','Spine')
    X['Neck']=pl('Neck','Chest');Q['Neck']=Q['Chest']*E3(hd*.4);X['Head']=pl('Head','Neck');Q['Head']=Q['Neck']*E3(hd*.6)
    Rc=Q['Chest'];cs=lambda p:X['Chest']+Rc.apply(A(p)-H['Chest'])
    for s,w,e in(('L','wL','eL'),('R','wR','eR')):
        sh,ua,fo,ha=[k+'.'+s for k in('Shoulder','UpperArm','Forearm','Hand')];q=1 if s=='L' else -1
        Q[sh]=Rc*E3((0,-P['shr'][0 if s=='L' else 1]*q,0));X[sh]=pl(sh,'Chest');X[ua]=pl(ua,sh);alvo=cs(P[w])
        if s=='L':k=P['pl'][0];alvo=alvo*(1-k)+(root+A(P[w]))*k;qm=E3(P['aw'])*R0.inv();fz=min((alvo+qm.apply(p-H[ha]))[2] for p in PTAS)-root[2];alvo=alvo+A([0,0,max(.003-fz,0)])*(1 if k<.999 else 0)
        el,wr,er=ik(X[ua],alvo,ln(ua,fo),ln(fo,ha),Rc.apply(P[e]));nota('mao'+s,er)
        g_=swing(H[fo]-H[ua],Q[sh].inv().apply(el-X[ua]));Q[ua]=Q[sh]*g_;X[fo]=el;Q[fo]=Q[ua]*swing(H[ha]-H[fo],Q[ua].inv().apply(wr-el));X[ha]=wr;ax=nz(H[ha]-H[fo])
        if s=='L':tw=twist(Q[fo].inv()*qm,ax);Q[fo]=Q[fo]*R.from_rotvec(ax*tw*.6);Q[ha]=qm;nota('punho',np.degrees((Q[fo].inv()*qm).magnitude()));nota('giro',abs(np.degrees(tw)))
        else:Q[ha]=Q[fo]*E3(P['gR'])
    X['Staff']=pl('Staff','Hand.L');Q['Staff']=Q['Hand.L'];dF={}
    for s in'LR':
        t_,sn,ft=['%s.%s'%(k,s) for k in('Thigh','Shin','Foot')];f,fr=A(P['f'+s]),P[f'f{s}r'];X[t_]=pl(t_,'Hips');yaw=E3((0,0,fr[1]));d=DS[s];rp=R.from_rotvec(cruz3(d,[0,0,-1.])*np.radians(fr[0]))
        Qf=yaw*rp;c0=H[ft]*[1,1,0];gp=lambda p:c0+yaw.apply(p-c0);bl=(c0+d*.065) if fr[0]>0 else (c0-d*.02);ank=root+f+gp(bl)+Qf.apply(H[ft]-bl)
        if lf>1e-4:pc=X['Hips']+Q['Hips'].apply(H[ft]-H['Hips']);ank=ank*(1-lf)+pc*lf;Qf=sl(Qf,Q['Hips']*rp,lf)
        fz=(ank+Qf.apply(FP[s]))[:,2].min()-root[2]-.001;ank=ank+A([0,0,max(-fz,0)])*(lf>1e-4)
        kn,an,er=ik(X[t_],ank,ln(t_,sn),ln(sn,ft),Q['Hips'].apply([0,-1.,0]));nota('perna'+s,er);Q[t_]=Q['Hips']*swing(H[sn]-H[t_],Q['Hips'].inv().apply(kn-X[t_]));X[sn]=kn;Q[sn]=Q[t_]*swing(H[ft]-H[sn],Q[t_].inv().apply(ank-kn));X[ft]=ank;Q[ft]=Qf
        dF[s]=ank-(X['Hips']+Q['Hips'].apply(H[ft]-H['Hips']))   # quanto o pe saiu de baixo do quadril
    # saia: cai pela gravidade, abre para o pe que avanca e nunca passa do chao
    yw=E3((0,0,P['hr'][2]));gv=.65*(1-lf)+.12*lf;ciclo=max(1,round(N/50))
    for i in range(NC):
        a,b=f'Skirt{i}a',f'Skirt{i}b';v0=SKT[i]-SKB[i];L=np.linalg.norm(v0);bp=X['Hips']+Q['Hips'].apply(SKB[i]-H['Hips']);v=Q['Hips'].apply(v0)*(1-gv)+yw.apply(v0)*gv;u=yw.apply(SKU[i])
        d=(dF['L']*SKL[i]+dF['R']*(1-SKL[i]))*[1,1,0];k=float(d@u);v=v+(d*(.75 if k>0 else .40)+u*(P['ab'][0]+max(-P['hp'][2],0)*.35))*(1-lf)
        v=v+(u*.011*sin(2*pi*ciclo*t/N-i*.8)+cruz3([0,0,1.],u)*.006*sin(2*pi*ciclo*t/N-i*.8-1.))*P['wv'][0];v=nz(v)*L
        if lf>0:v[2]=v[2]*(1-lf)+lf*min(v[2],root[2]+.05-bp[2]);v=nz(v)*L
        PI_=PISO+.20*lf*(1-lf);piso=root[2]+PI_-bp[2]
        if v[2]<piso:   # agachou: a cadeia inteira abre um pouco e a barra dobra e se espalha no chao
            z_=min(v[2]+min(piso-v[2],.045),.2);h=v*[1,1,0];h=nz(h if np.linalg.norm(h)>1e-3 else u);v=h*sqrt(max(L*L-z_*z_,1e-6))+A([0,0,z_])
        rel=swing(v0,Q['Hips'].inv().apply(v));Qa=Q['Hips']*rel;pj=bp+Qa.apply(H[b]-H[a])
        if pj[2]<root[2]+PISO:w_=pj-bp;l_=np.linalg.norm(w_);z_=min(root[2]+PISO-bp[2],l_*.9);h=nz(w_*[1,1,0]);n_=h*sqrt(l_*l_-z_*z_)+A([0,0,z_]);Qa=swing(w_,n_)*Qa;pj=bp+n_
        vb=Qa.apply(T[b]-H[b]);Qb=Qa;z_=root[2]+PI_-pj[2]
        ENC[i]=1.
        if vb[2]<z_-1e-9:l_=np.linalg.norm(vb);ENC[i]=1-.62*min((z_-vb[2])/l_,1.)*(1-lf);l_*=ENC[i];h=nz(vb*[1,1,0]);z_=min(z_,l_*.9);Qb=swing(vb,h*sqrt(l_*l_-z_*z_)+A([0,0,z_]))*Qa
        S[a]=Q['Hips'].inv()*Qa;S[b]=Qa.inv()*Qb
    w=P['wv'][0];g=lambda f_,k=2.:E3((k*sin(2*pi*ciclo*t/N-f_)*w,k*.8*sin(2*pi*ciclo*t/N-f_-.7)*w,0))
    Gv=lambda b,p,k:sl(I,swing(nz(T[b]-H[b]),Q[p].inv().apply(nz(sl(I,Q[p],.0).apply(T[b]-H[b])))),k)   # puxa o cabelo de volta para a vertical
    for i in range(1,5):S[f'Pony{i}']=(Gv('Pony1','Head',.15*(1-lf)) if i==1 else I)*g(i*.7,1.+.7*i)
    for s in'LR':S['Lock.'+s]=Gv('Lock.'+s,'Head',.5*(1-lf))*g(.5,1.)
    a=np.radians(P['gy'][0])
    if abs(a)>1e-7:
        G=R.from_rotvec([0,0,a])
        for b in X:
            if b=='Root':continue
            X[b]=EIXO+G.apply(X[b]-EIXO)
            if b in Q:Q[b]=G*Q[b]
    return Q,X,S
SEC=[('Pony1','Head',15,.40,.10,14),('Pony2','Pony1',13,.38,.14,18),('Pony3','Pony2',11,.36,.16,22),('Pony4','Pony3',10,.34,.18,26),('Lock.L','Head',17,.45,.06,8),('Lock.R','Head',17,.45,.06,8)]
for i in range(NC):SEC+=[(f'Skirt{i}a','Hips',15,.55,.07,9),(f'Skirt{i}b',f'Skirt{i}a',11,.45,.12,15)]
exec(open('/root/w/clipes_fe.py').read())
CL=desvia(CL,DV)
if os.path.exists('/root/w/fx_fe.py') and not os.environ.get('SEMFX'):exec(open('/root/w/fx_fe.py').read())
else:H0=monta_fx((),escudo(SH,SHY),SHY);fx=lambda c,f,Q,X:(lambda r:(fx_escudo(r,H0,c,f),r)[1])({'fx_shield':(H0['fx_shield'],I,(.001,)*3)})
if __name__=='__main__':
    SEC_F={};ENQ={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    def quadro(nm,f):
        Q,X,S=solve(CL[nm][0](f),f,CL[nm][1]);EN=list(ENC);ENQ[nm,f]=EN
        for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
        for i in range(NC):   # a mola da saia tambem respeita o chao
            a,b=f'Skirt{i}a',f'Skirt{i}b';fl=X['Root'][2]+PISO-.008
            for k,e in((a,H[b]),(b,T[b])):
                if k==b:X[b]=X[a]+Q[a].apply(H[b]-H[a])
                w_=Q[k].apply(e-H[k])*(EN[i] if k==b else 1);z_=fl-X[k][2];l_=np.linalg.norm(w_);z_=min(z_,l_*.95)
                if w_[2]<z_:q_=swing(w_,nz(w_*[1,1,0])*sqrt(l_*l_-z_*z_)+A([0,0,z_]));Q[k]=q_*Q[k];Q[b]=q_*Q[b] if k==a else Q[b]
        return Q,X
    for nm in ORDER:
        err.clear();mn={};pu=[]
        for f in range(CL[nm][1]+1):
            err.pop('punho',0);Q,X=quadro(nm,f);pu.append(round(err['punho']))
            for g in sorted(set(dm)):
                k=(X[g]+Q[g].apply(co[dm==g][::2]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,'punho por quadro (cada 3)',pu[::3]) if max(pu)>60 else 0;print(nm,CL[nm][1],{k:round(v,3) for k,v in err.items()},'alturas min',{k:v for k,v in mn.items() if v[0]<-.006})
    grava(CL,ORDER,quadro,fx,OUT)
    for nm in ORDER:   # a barra encolhe no comprimento (eixo Y do osso) quando o pano se amontoa no chao
        cb=bpy.data.actions[nm].layers[0].strips[0].channelbag(bpy.data.actions[nm].slots[0]);N=CL[nm][1];K=A([ENQ[nm,f] for f in range(N+1)])
        for i in range(NC):
            if K[:,i].min()>.9995:continue
            fc=[c for c in cb.fcurves if c.data_path==f'pose.bones["Skirt{i}b"].scale' and c.array_index==1][0];fc.keyframe_points.clear();fc.keyframe_points.add(N+1);fc.keyframe_points.foreach_set('co',np.c_[np.arange(N+1),K[:,i]].ravel());fc.keyframe_points.foreach_set('interpolation',[1]*(N+1));fc.update()
    sc.frame_set(0);bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT+'.blend'),compress=True)
    if len(sys.argv)<3:exporta(OUT)
