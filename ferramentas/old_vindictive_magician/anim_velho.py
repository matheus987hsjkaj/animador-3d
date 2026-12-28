# Old Vindictive Magician: rig.blend -> 7 clipes + efeitos. uso: python anim_velho.py SAIDA [sem_glb]
import sys,os;sys.path.insert(0,'/root/w')
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.14;NM='Old_Vindictive_Magician'
sc,rg,o,H,T,PAR,BO=abre('/root/w/velho/rig.blend',NM+'_Rig',NM)
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
CJ=co[dm=='Staff'];TIP0=CJ[CJ[:,2]<.02].mean(0)*[1,1,0];D0=nz(T['Staff']-H['Staff']);GEMA=CJ[(CJ[:,2]>.78)&(CJ[:,2]<.86)].mean(0);print('cajado ponta',TIP0,'joia',GEMA)
DED=('Index','Middle','Ring','Little','Thumb');PC_=np.mean([H[d+'1'] for d in DED[:4]],0);DM=nz(PC_-H['Hand.L']);PN=nz(cruz3(DM,H['Index1']-H['Little1']))
if PN@(np.mean([T[d+'2'] for d in DED],0)-PC_)<0:PN=-PN   # normal da palma, para onde os dedos fecham
PALMA=(H['Hand.L']+PC_)/2+PN*.03;print('palma normal',PN.round(2),'direcao',DM.round(2))
def eixo(d):
    u=nz(H[d+'2']-H[d+'1']);alvo=nz(PALMA+DM*.03-T[d+'2']) if d=='Thumb' else PN;return nz(cruz3(u,alvo-u*(alvo@u)))
AXD={d:eixo(d) for d in DED}
CAPA=[i for i in range(8)];RAD={i:nz((H[f'Cape{i}b']-A([0,.02,0]))*[1,1,0]) for i in CAPA}
# hp/hr quadril, sp/ch tronco, hd cabeca no mundo, jw queixo; sb/sd ponta e inclinacao do cajado no mundo, sg mao desliza no cabo; wL punho esquerdo no espaco do peito, gL dobra/lado/giro da mao, fg dedos; fr/tr barra do manto na frente e atras; vt capa ao vento
BASE=dict(hp=(0,0,0),hr=(0,0,0),sp=(0,0,0),ch=(0,0,0),hd=(0,0,0),jw=(0,),sb=(0,0,0),sd=(0,0),sg=(0,),eR=(-.8,.5,-.6),wL=tuple(H['Hand.L']),eL=(.7,.5,-.8),gL=(0,0,0),fg=(0,0,0,0,0),shr=(0,0),rz=(0,),fr=(0,0),tr=(0,0),vt=(0,0),lag=(0,0,0))
curve=fcurva(BASE);err={};KC={}
FAR=nz(H['Hand.R']-H['Forearm.R']);FAL=nz(H['Hand.L']-H['Forearm.L']);fl_=nz(FAL-D0*(FAL@D0))
def nota(k,v,t,f=max):
    v=round(float(v),3)
    if k not in err or v>err[k][0]:err[k]=(v,t)
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};root=X['Root'];pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    Q['Hips']=E3(P['hr']);X['Hips']=root+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']);X['Chest']=pl('Chest','Spine');Rc=Q['Chest']
    hw=E3(P['hd']);dif=(Rc.inv()*hw).as_rotvec();m=np.degrees(np.linalg.norm(dif));LIM=14
    if m>1e-6:k=LIM*np.tanh(m/LIM)/m;hw=Rc*R.from_rotvec(dif*k)   # capacete encaixado no casco: gira pouco
    Q['Head']=hw;X['Head']=pl('Head','Chest');X['Jaw']=pl('Jaw','Head');Q['Jaw']=hw*E3((-P['jw'][0],0,0))
    cs=lambda p:X['Chest']+Rc.apply(A(p)-H['Chest'])
    for i,s in enumerate('LR'):q=1 if s=='L' else -1;Q['Shoulder.'+s]=Rc*E3((0,-P['shr'][i]*q,0));X['Shoulder.'+s]=pl('Shoulder.'+s,'Chest');X['UpperArm.'+s]=pl('UpperArm.'+s,'Shoulder.'+s)
    # cajado manda, a mao direita acompanha
    Qs=E3((P['sd'][0],P['sd'][1],0));base=root+TIP0+P['sb'];pS=lambda p:base+Qs.apply(A(p)-TIP0);ax=Qs.apply(D0);gp=pS(H['Staff'])+ax*P['sg'][0];a,b=ln('UpperArm.R','Forearm.R'),ln('Forearm.R','Hand.R');Qh=Qs
    for _ in range(6):
        wr=gp+Qh.apply(H['Hand.R']-H['Staff']);el,w2,er=ik(X['UpperArm.R'],wr,a,b,Rc.apply(P['eR']));fd=nz(w2-el);far=Qs.apply(FAR);u=nz(far-ax*(far@ax));v=nz(fd-ax*(fd@ax));tw=atan2(float(cruz3(u,v)@ax),float(u@v));Qh=R.from_rotvec(ax*np.clip(tw,-1.3,1.3))*Qs
    wr=gp+Qh.apply(H['Hand.R']-H['Staff']);el,w2,er=ik(X['UpperArm.R'],wr,a,b,Rc.apply(P['eR']));nota('maoR_longe',er,t)
    ua,fo,ha='UpperArm.R','Forearm.R','Hand.R';Q[ua]=Q['Shoulder.R']*swing(H[fo]-H[ua],Q['Shoulder.R'].inv().apply(el-X[ua]));X[fo]=el;Q[fo]=Q[ua]*swing(H[ha]-H[fo],Q[ua].inv().apply(w2-el));X[ha]=wr;fd=nz(w2-el)
    rel=Q[fo].inv()*Qh;tw=twist(rel,FAR);Q[fo]=Q[fo]*R.from_rotvec(FAR*tw*.6);Q[ha]=Qh;nota('dobraR',np.degrees(np.arccos(np.clip(fd@Qh.apply(FAR),-1,1))),t);nota('giroR',abs(np.degrees(tw)),t)
    Q['Staff']=Qs;X['Staff']=gp-ax*P['sg'][0]
    # braco esquerdo
    ua,fo,ha='UpperArm.L','Forearm.L','Hand.L';el,wr,er=ik(X[ua],cs(P['wL']),ln(ua,fo),ln(fo,ha),Rc.apply(P['eL']));nota('maoL_longe',er,t);Q[ua]=Q['Shoulder.L']*swing(H[fo]-H[ua],Q['Shoulder.L'].inv().apply(el-X[ua]));X[fo]=el;Q[fo]=Q[ua]*swing(H[ha]-H[fo],Q[ua].inv().apply(wr-el));X[ha]=wr
    nota('cotoveloL',np.degrees(np.arccos(np.clip(nz(el-X[ua])@nz(wr-el),-1,1))),t);nota('cotoveloL_acima',el[2]-X[ua][2],t)
    g=np.radians(P['gL']);ex=nz(cruz3(DM,PN));Q[ua]=Q[ua]*R.from_rotvec(nz(H[fo]-H[ua])*g[2]*.2);Q[fo]=Q[fo]*R.from_rotvec(FAL*g[2]*.5);Q[ha]=Q[fo]*R.from_rotvec(FAL*g[2]*.3)*R.from_rotvec(PN*g[1])*R.from_rotvec(ex*g[0])   # g[0]>0 fecha a mao para a palma
    for d,c in zip(DED,P['fg']):
        c=np.radians(c);X[d+'1']=pl(d+'1',ha);Q[d+'1']=Q[ha]*R.from_rotvec(AXD[d]*c*.55);X[d+'2']=pl(d+'2',d+'1');Q[d+'2']=Q[d+'1']*R.from_rotvec(AXD[d]*c*.75)
    # manto: barra no chao, meio entre a barra e o quadril
    hpL=X['Hips']-P['lag'];desce=max(0,-P['hp'][2]);yw=E3((0,0,P['hr'][2]*.5))
    for i in range(8):
        r=nz((H[f'Hem{i}']-A([0,.02,0]))*[1,1,0]);w=(1+r[1])/2;off=A([*(P['fr']*(1-w)+P['tr']*w),0]);hm=root+H[f'Hem{i}']+off+r*desce*.10;top=hpL+Q['Hips'].apply(H[f'Mid{i}']-H['Hips']);md=.5*top+.5*(hm+H[f'Mid{i}']-H[f'Hem{i}'])+r*desce*.42
        X[f'Hem{i}']=hm;Q[f'Hem{i}']=I;X[f'Mid{i}']=md;Q[f'Mid{i}']=sl(I,yw,.8)
    # bolsa das costas e capa pendem na vertical
    S['Bag']=sl(I,Rc.inv()*E3((P['ch'][0]*0,0,0))*I,.0);yaw_g=P['hr'][2]+P['sp'][2]+P['ch'][2];yaw=yaw0=E3((0,0,yaw_g))
    S['Bag']=Rc.inv()*sl(Rc,yaw,.30)
    for i in CAPA:
        a,b=f'Cape{i}a',f'Cape{i}b';h=pl(a,'Chest');r=T[b]-H[a];yaw=yaw0 if i<5 or yaw_g<0 else E3((0,0,yaw_g*(.6,.25,.0)[i-5]));u=yaw.apply(RAD[i]);z0=root[2]+max(.075,T[b][2]*.75)+.22*desce;g=h+yaw.apply(r);cai=max(0,z0-g[2]);g[2]=max(g[2],z0);g=g+u*cai*.55
        tr_=max(0,-RAD[i][1]*-1);g=g+A([0,1,0])*P['vt'][0]*(.5+.5*tr_)+u*P['vt'][1]*.6+A([0,0,abs(P['vt'][0])*.35+P['vt'][1]*.35])
        la,lb=ln(b,a),np.linalg.norm(T[b]-H[b]);Lt=np.linalg.norm(g-h);kc=float(np.clip((Lt+.35*max(0,la+lb-Lt)-lb)/la,.25,1));KC[b]=kc
        q0=yaw;md,en,_=ik(h,g,la*kc,lb,u+A([0,0,.10]));vv=yaw.apply(H[b]-H[a]);ww=yaw.apply(T[b]-H[b])
        Lr=np.linalg.norm(r);kk=sm((Lt/Lr-.94)/.06);md=md*(1-kk)+(h+swing(yaw.apply(r),g-h).apply(vv))*kk;en=en*(1-kk)+g*kk   # sem salto entre o pano solto e o pano dobrado
        qa=swing(vv,md-h)*yaw;qb=swing(qa.apply(T[b]-H[b]),en-md)*qa;S[a]=Rc.inv()*qa;S[b]=qa.inv()*qb
    return Q,X,S
SEC=[('Bag','Chest',13,.38,.10,9)]+[(f'Cape{i}a','Chest',12,.5,.10,14) for i in CAPA]+[(f'Cape{i}b',f'Cape{i}a',10,.42,.14,20) for i in CAPA]
exec(open('/root/w/clipes_velho.py').read())
exec(open('/root/w/fx_velho.py').read())
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    CA={}
    def quadro(nm,f):
        if (nm,f) not in CA:
            Q,X,S=solve(CL[nm][0](f),f,CL[nm][1]);kc=dict(KC)
            for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p])*kc.get(b,1.);Q[b]=Q[p]*SEC_F[nm][f][b]
            CA[nm,f]=Q,X
        return CA[nm,f]
    # efeito escondido espera no lugar do quadro visivel mais proximo: nao pisca fora do lugar a 60 quadros por segundo
    fx_cru=fx;_fx={}
    def fx(clip,f,Q,X):
        if clip not in _fx:
            Lq=[fx_cru(clip,i,*quadro(clip,i)) for i in range(CL[clip][1]+1)];S_=[dict(r) for r in Lq]
            for b in Lq[0]:
                if b=='fx_shield':continue
                v=[i for i in range(len(Lq)) if max(Lq[i][b][2])>.0011]
                if v:
                    for i in range(len(Lq)):
                        if i not in v:k=min(v,key=lambda j:abs(j-i));S_[i][b]=(Lq[k][b][0],Lq[k][b][1],Lq[i][b][2])
            _fx[clip]=S_
        return _fx[clip][f]
    for nm in ORDER:
        err.clear();mn={}
        for f in range(CL[nm][1]+1):
            solve(CL[nm][0](f),f);Q,X=quadro(nm,f)
            for g in sorted(set(dm)):
                k=(X[g]+Q[g].apply(co[dm==g][::2]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],err,'abaixo do chao',{k:v for k,v in mn.items() if v[0]<-.008})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
    print('FIM')
