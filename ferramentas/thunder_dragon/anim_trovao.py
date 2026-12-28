# Thunder Dragon: rig.blend -> 7 clipes + efeitos. uso: python anim_trovao.py SAIDA [sem_glb]
import sys,os;sys.path.insert(0,'/root/w')
import motor as m_;from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.20
sc,rg,o,H,T,PAR,BO=abre('trovao/rig.blend','Thunder_Dragon_Rig','Thunder_Dragon')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
# referencial da cabeca no repouso (medido pelos olhos em rig_trovao.py): f focinho, l esquerda do monstro, u cima
HO=A([-.0686,-.110,.830]);HF=nz([-.4869,-.4590,-.7431]);HU=nz([-.5304,-.5205,.6691]);HL=nz([.694,-.72,-.01]);iH=lambda a,b,c:HO+a*HF+b*HL+c*HU
GARG,BOCA=iH(.000,0,-.052),iH(.105,0,-.062);EIXO=nz(BOCA-GARG);CH_L,CH_R=iH(-.10,.045,.045),iH(-.10,-.045,.045)
QH=lambda e:R.from_rotvec([0,0,np.radians(e[2])])*R.from_rotvec(HL*np.radians(e[0]))*R.from_rotvec(HF*np.radians(e[1]))   # (abaixa o focinho, rola, gira para a esquerda)
NT=16
# hp quadril; hr/sp/ch tronco; n cada osso do pescoco; h cabeca; j boca; asas: wu sobe, ws leva para tras, wp inclina, wb dobra, wc curva (w? = as duas; dL/dR somam em cada lado)
# lo: volta do corpo (inclina, rola, gira); lb: cauda de baixo; wa: ondulacao (volta, cauda lado, cauda frente); wf: fase; sg: quanto a volta resiste ao giro do quadril; tr: tremor; rz: raiz; gy: gira o monstro todo
BASE=dict(hp=(0,0,.068),hr=(0,0,0),sp=(0,0,0),ch=(0,0,0),n=(0,0,0),h=(-16,0,26),j=(.12,),am=(0,),mx=(0,-2.2,.34),wu=(14,),ws=(8,),wp=(4,),wb=(2,),wc=(4,),dL=(0,0,0,0,0),dR=(11,4,3,1,-2),
 lo=(-11,0,0),lb=(0,0,0),wa=(1.,1.,1.),wf=(0,),tr=(0,),rz=(0,),sg=(.35,),gy=(0,))
DV=json.load(open('desvio_trovao.json')) if os.path.exists('desvio_trovao.json') else {}
curve=fcurva(BASE);err={}
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    tr=P['tr'][0]*A([np.sin(t*2.6),np.sin(t*3.4+1)*.7,np.sin(t*2.1+2)*.8])
    QY=E3((0,0,P['gy'][0]));qh0=E3(P['hr']);Q['Hips']=QY*qh0;X['Hips']=X['Root']+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']+tr);X['Chest']=pl('Chest','Spine')
    q0=QY*sl(I,QY.inv()*Q['Chest'],.5)*QH(P['h']+tr*1.6);qh=q0;am=P['am'][0]
    for it in range(4 if am>1e-3 else 1):
        if am>1e-3:
            m0=X['Head']+qh.apply(GARG-H['Head']) if it else A([0,-.3,.75]);qh=sl(q0,swing(QH((0,0,46.)).apply(EIXO),nz(P['mx']-m0))*QH((0,0,46.)),am)
        pv='Chest'
        for i in range(1,6):b=f'Neck{i}';X[b]=pl(b,pv);Q[b]=sl(Q['Chest'],qh,[.10,.28,.50,.72,.90][i-1])*E3(P['n']*[.6,1,1,.8,.4][i-1]);pv=b
        X['Head']=pl('Head',pv);Q['Head']=qh
    X['Jaw']=pl('Jaw','Head');Q['Jaw']=qh*R.from_rotvec(HL*np.radians(P['j'][0]*30))
    Rz=lambda a,q:R.from_rotvec([0,0,np.radians(a)*q]);Ry=lambda a,q:R.from_rotvec([0,np.radians(a)*q,0]);Rx=lambda a:R.from_rotvec([np.radians(a),0,0])
    for s in 'LR':
        q=1 if s=='L' else -1;wu,ws,wp,wb,wc=[P[k][0]+P['d'+s][i] for i,k in enumerate(('wu','ws','wp','wb','wc'))];w1,w2=f'Wing1.{s}',f'Wing2.{s}';X[w1]=pl(w1,'Chest')
        rel=Rz(ws,q)*Ry(-wu,q)*Rx(wp);Q[w1]=Q['Chest']*sl(I,rel,.55);X[w2]=pl(w2,w1);Q[w2]=Q['Chest']*rel*Rz(wb,q)*Ry(wc,q)
        for k in(3,4,5):S[f'Wing{k}.{s}']=Rz(wb*[1,1,.9][k-3],q)*Ry(wc,q)
    # corpo: a volta segue o tronco so em parte; uma onda desce ate a ponta da cauda
    wf=P['wf'][0];tb=sl(I,qh0.inv(),P['sg'][0]);lo=P['lo']+A([min(P['sp'][0]+P['ch'][0],0)*1.1,0,0]);pv='Hips'
    for i in range(NT):
        b=f'Tail{i+1:02d}'
        if i<7:
            e=E3(lo/7+A([.35*np.sin(wf-.5*i),.9*np.sin(wf-.45*i+.6),.3*np.sin(wf-.5*i+1.4)])*P['wa'][0]);X[b]=pl(b,pv);Q[b]=Q[pv]*(tb*e if i==0 else e);pv=b
        else:
            k=(i-6)/9;S[b]=E3(P['lb']/9+A([(1.5+2.6*k)*np.sin(wf-.62*i+1.2)*P['wa'][2],(2.0+4.2*k)*np.sin(wf-.62*i)*P['wa'][1],1.2*np.sin(wf-.62*i+2)*P['wa'][2]]))
    return Q,X,S
SEC=[(f'Wing{k}.{s}',f'Wing{k-1}.{s}',19-1.5*(k-3),.50,.10,14) for s in 'LR' for k in range(3,6)]+[(f'Tail{i+1:02d}',f'Tail{i:02d}',13-.45*(i-7),.50,.07,16) for i in range(7,NT)]
RAIO=[.050,.048,.045,.044,.041,.036,.030,.026,.018,.008]   # raio da cauda no fim de cada osso Tail07..Tail16
def cauda_fora(Q,X):   # a cauda pousa no chao em vez de atravessar
    z0=X['Root'][2]
    for i in range(7,NT):
        b=f'Tail{i+1:02d}';p=f'Tail{i:02d}'
        X[b]=X[p]+Q[p].apply(H[b]-H[p])
        for _ in range(2):   # nem entra na volta da frente
            t=X[b]+Q[b].apply(T[b]-H[b]);bd=9
            for k in range(4):
                a=X[f'Tail{k+1:02d}'];c=X[f'Tail{k+2:02d}']-a;u=np.clip((t-a)@c/(c@c),0,1);w=t-a-u*c;m=np.linalg.norm(w)
                if m<bd:bd,bw=m,w
            fo=RAIO[i-6]+.076-bd
            if i<9 or fo<=0:break
            q=swing(t-X[b],t+bw/bd*fo-X[b])
            for j in range(i,NT):k=f'Tail{j+1:02d}';Q[k]=q*Q[k]
        d=Q[b].apply(T[b]-H[b]);L=np.linalg.norm(d);fl=z0+RAIO[i-6]+.002;dz=fl-(X[b]+d)[2]
        if dz>0:
            nz_=np.clip((fl-X[b][2])/L,-.98,.98);h=d*[1,1,0];h=nz(h) if np.linalg.norm(h)>1e-4 else A([0,1.,0]);q=swing(d,h*np.sqrt(1-nz_**2)+A([0,0,nz_]))
            for j in range(i,NT):k=f'Tail{j+1:02d}';Q[k]=q*Q[k]
exec(open('/root/w/clipes_trovao.py').read())
CL=desvia(CL,DV)
if __name__=='__main__' and os.path.exists('/root/w/fx_trovao.py') and 'sem_fx' not in sys.argv:exec(open('/root/w/fx_trovao.py').read())
elif __name__=='__main__':
    esc=escudo(SH,SHY);H0=monta_fx((),esc,SHY)
    def fx(clip,f,Q,X):r={q:(H0[q],I,(.001,)*3) for q in H0};fx_escudo(r,H0,clip,f);return r
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    def quadro(nm,f):
        Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
        for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
        cauda_fora(Q,X);return Q,X
    if 'fx' in globals() and '_pre' in globals():_pre()
    # o jogo interpola entre quadros: efeito escondido ja espera no lugar do quadro vizinho em que aparece, para nao piscar fora do lugar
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
        mn=(9,0,'')
        for f in range(0,CL[nm][1]+1,2):
            Q,X=quadro(nm,f)
            for g in set(dm):
                k=(X[g]+Q[g].apply(co[dm==g][::3]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn[0]:mn=(round(float(k),3),f,g)
        print(nm,CL[nm][1],'ponto mais baixo',mn)
    grava(CL,ORDER,quadro,fx,OUT)
    if 'sem_glb' not in sys.argv:exporta(OUT)
