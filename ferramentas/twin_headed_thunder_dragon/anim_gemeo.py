# Twin-Headed Thunder Dragon: rig.blend -> 7 clipes + efeitos. uso: python anim_gemeo.py SAIDA [sem_glb]
import sys,os;sys.path.insert(0,'/root/w')
import motor as m_;from motor import *
from linha_gemeo import NT
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.22;NOME='Twin_Headed_Thunder_Dragon'
sc,rg,o,H,T,PAR,BO=abre('twin/rig.blend',NOME+'_Rig',NOME)
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
HL=nz([.963,.27,0]);HF=nz([.27,-.963,0]);EU=nz([.165,.07,.015])          # eixos medidos: cabeca (lado e frente) e cantos da boca de cima
CH0,CH1=A([.012,-.432,.330]),A([.014,-.415,.722])                            # base e ponta do chifre
BC=A([-.116,-.175,.535]);BB=A([-.045,-.33,.17])                             # meio da boca de cima e da boca de baixo
QH=lambda e:R.from_rotvec([0,0,np.radians(e[2])])*R.from_rotvec(HL*np.radians(e[0]))*R.from_rotvec(HF*np.radians(e[1]))   # (abaixa o focinho, rola, gira para a esquerda)
# apoio dos pes: as pontas das garras e o calcanhar tocam a carta
APO={};LAT={}
for s in'LR':
    c=co[dm=='Toes.'+s];tips=[];cc=c.copy()
    for _ in range(3):i=cc[:,2].argmin();tips.append(cc[i]);cc=cc[np.linalg.norm(cc-cc[i],axis=1)>.07]
    tips=A(tips);nn=np.cross(tips[1]-tips[0],tips[2]-tips[0]);nn=nz(nn*np.sign(nn[2]));q=swing(nn,[0,0,1])
    q=I   # os pes ja vem planos no modelo
    dz=-(H['Toes.'+s]+q.apply(c-H['Toes.'+s]))[:,2].min();APO[s]=(q,dz);d=(T['Toes.'+s]-H['Toes.'+s])*[1,1,0];LAT[s]=nz(np.cross([0,0,1],d));print('pe',s,tips.round(3).tolist(),'giro',round(np.degrees(q.magnitude()),1),'dz',round(dz,3))
# hp quadril; hr tronco; ch peito; n pescoco; h cabeca (absoluta); j queixo (- fecha, + abre); u boca de cima (+ fecha, - abre); tb dorso (inclina, gira); tl cauda (inclina, gira); wa ondulacao da cauda; wf fase
# fL/fR posicao do pe; fLr/fRr (ponta para baixo, gira); mL/mR inclina a canela; tr tremor; rz raiz
BASE=dict(hp=(0,0,.004),hr=(0,0,0),ch=(-1,0,0),n=(0,0,0),h=(-5,0,0),j=(-11,),u=(6,),tb=(0,0),tl=(0,0),wa=(1.,),wf=(0,),tr=(0,),rz=(0,),
 fL=(0,0,0),fLr=(0,0),fR=(0,0,0),fRr=(0,0),mL=(0,),mR=(0,))
DV=json.load(open('desvio_gemeo.json')) if os.path.exists('desvio_gemeo.json') else {}
curve=fcurva(BASE);err={}
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    tr=P['tr'][0]*A([np.sin(t*2.6),np.sin(t*3.4+1)*.7,np.sin(t*2.1+2)*.8])
    Q['Hips']=E3(P['hr']+tr*.5);X['Hips']=X['Root']+H['Hips']+P['hp'];Q['Chest']=Q['Hips']*E3(P['ch']);X['Chest']=pl('Chest','Hips');qh=QH(P['h']+tr*1.3)
    X['Neck']=pl('Neck','Chest');Q['Neck']=sl(Q['Chest'],qh,.5)*E3(P['n']);X['Head']=pl('Head','Neck');Q['Head']=qh
    X['Jaw']=pl('Jaw','Head');Q['Jaw']=qh*R.from_rotvec(HL*np.radians(P['j'][0]));X['JawUp']=pl('JawUp','Head');Q['JawUp']=qh*R.from_rotvec(EU*np.radians(P['u'][0]))
    for s in 'LR':
        th,sn,ft,to=[k+'.'+s for k in('Thigh','Shin','Foot','Toes')];X[th]=pl(th,'Hips');yaw=E3((0,0,P[f'f{s}r'][1]));qa,dz=APO[s]
        ball=X['Root']+H[to]+[0,0,dz]+P['f'+s];Q[to]=yaw*R.from_rotvec(LAT[s]*np.radians(P[f'f{s}r'][0]))*qa;X[to]=ball
        mm=P['m'+s][0]+max(-(P['hp'][2]),-.06)*70-P['hp'][1]*60;Q[ft]=yaw*R.from_rotvec(LAT[s]*np.radians(mm+P[f'f{s}r'][0]*.8));an=ball+Q[ft].apply(H[ft]-H[to])
        a_,b_=ln(th,sn),ln(sn,ft);u0=nz(H[ft]-H[th]);r0=H[sn]-H[th];u=nz(an-X[th]);pole=(swing(u0,u)*sl(I,Q['Hips'],.5)*yaw).apply(r0-u0*(r0@u0));kn,an2,er=ik(X[th],an,a_,b_,pole);err[s]=max(err.get(s,0),abs(er))
        Q[th]=Q['Hips']*swing(H[sn]-H[th],Q['Hips'].inv().apply(kn-X[th]));X[sn]=kn;Q[sn]=Q[th]*swing(H[ft]-H[sn],Q[th].inv().apply(an2-kn));X[ft]=an2
        if er>1e-4:X[to]=an2+Q[ft].apply(H[to]-H[ft])
    # dorso segue o quadril; a cauda ondula da base a ponta
    wf,wa=P['wf'][0],P['wa'][0];pv='Hips';tb=sl(I,Q['Hips'].inv(),.35)
    for i in range(NT):
        b=f'Tail{i+1:02d}';k=i/(NT-1)
        if i<4:
            e=E3((P['tb'][0]/4,0,P['tb'][1]/4+wa*.7*np.sin(wf-.35*i)));X[b]=pl(b,pv);Q[b]=Q[pv]*(tb*e if i==0 else e);pv=b
        else:S[b]=E3((P['tl'][0]/11+wa*(.4+1.6*k)*np.sin(wf-.45*i+1.3),0,P['tl'][1]/11+wa*(1.0+2.6*k)*np.sin(wf-.45*i)))
    return Q,X,S
SEC=[(f'Tail{i+1:02d}',f'Tail{i:02d}',13-.45*(i-4),.50,.09,15) for i in range(4,NT)]
RAIO=[.060,.055,.053,.050,.048,.044,.040,.036,.030,.024,.014,.006]   # raio da cauda no fim de Tail04..Tail15
def cauda_fora(Q,X):   # a cauda pousa no chao em vez de atravessar
    z0=X['Root'][2]
    for i in range(4,NT):
        b=f'Tail{i+1:02d}';p=f'Tail{i:02d}';X[b]=X[p]+Q[p].apply(H[b]-H[p]);d=Q[b].apply(T[b]-H[b]);L=np.linalg.norm(d);fl=z0+RAIO[i-3]+.002;dz=fl-(X[b]+d)[2]
        if dz>0:
            nz_=np.clip((fl-X[b][2])/L,-.98,.98);h=d*[1,1,0];h=nz(h) if np.linalg.norm(h)>1e-4 else A([0,1.,0]);q=swing(d,h*np.sqrt(1-nz_**2)+A([0,0,nz_]))
            for j in range(i,NT):k=f'Tail{j+1:02d}';Q[k]=q*Q[k]
exec(open('/root/w/clipes_gemeo.py').read())
CL=desvia(CL,DV)
if __name__=='__main__' and os.path.exists('/root/w/fx_gemeo.py') and 'sem_fx' not in sys.argv:exec(open('/root/w/fx_gemeo.py').read())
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
    # o jogo interpola entre quadros: efeito escondido ja espera no lugar do quadro vizinho em que aparece, para nao piscar fora do lugar
    fx_cru=fx;_fx={}
    def fx(clip,f,Q,X):
        if clip not in _fx:
            L=[fx_cru(clip,i,*quadro(clip,i)) for i in range(CL[clip][1]+1)];vis=lambda i,b:0<=i<len(L) and max(L[i][b][2])>.0011
            for b in L[0]:   # apagado por um quadro so e reaparece longe: fica apagado mais um
                for i in range(1,len(L)-1):
                    if b!='fx_shield' and not vis(i,b) and vis(i-1,b) and vis(i+1,b) and np.linalg.norm(L[i-1][b][0]-L[i+1][b][0])>.02:L[i+1][b]=(L[i+1][b][0],L[i+1][b][1],(.0001,)*3)
            S_=[dict(r) for r in L]
            for i in range(len(L)):
                for b in L[i]:
                    if b!='fx_shield' and not vis(i,b):
                        k=i+1 if vis(i+1,b) else i-1 if vis(i-1,b) else None
                        if k is not None:S_[i][b]=(L[k][b][0],L[k][b][1],L[i][b][2])
            _fx[clip]=S_
        return _fx[clip][f]
    for nm in ORDER:
        err.clear();[solve(CL[nm][0](f),f) for f in range(CL[nm][1]+1)];mn={}
        for f in range(0,CL[nm][1]+1):
            Q,X=quadro(nm,f)
            for g in set(dm):
                k=(X[g]+Q[g].apply(co[dm==g][::4]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],'perna fora do alcance',{k:round(float(v),4) for k,v in err.items()},'baixo',{k:v for k,v in mn.items() if v[0]<.012 and 'Toes' not in k})
    grava(CL,ORDER,quadro,fx,OUT)
    if 'sem_glb' not in sys.argv:exporta(OUT)
