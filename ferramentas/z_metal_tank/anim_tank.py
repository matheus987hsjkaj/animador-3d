# Z-Metal Tank: rig.blend -> 7 clipes + efeitos -> SAIDA.blend e SAIDA.glb. uso (em /root/w): python anim_tank.py SAIDA [sem_glb]
import sys;sys.path.insert(0,'/root/w')
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=.12;TK='/root/w/'
sc,rg,o,H,T,PAR,BO=abre('/root/w/tank/rig.blend','Z_Metal_Tank_Rig','Z_Metal_Tank')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
TIP={}
for s in'LR':c=co[dm=='Gun.'+s];a=nz(T['Gun.'+s]-H['Gun.'+s]);TIP[s]=H['Gun.'+s]+a*((c-H['Gun.'+s])@a).max()  # ponta da haste
EYE=A([0,-.186,.250])  # iris, frente do corpo
# canais: rz afunda tudo (carta); tp balanco do tanque, tL/tR balanco extra de cada lado (+ = garras sobem, apoio na esteira; - = apoio nas garras)
# p/r corpo entre as esteiras (deslocamento; inclina para a frente, rola, gira); gL/gR haste (para a frente a partir da pose original, abre para fora)
BASE=dict(rz=(0,),tp=(0,),tL=(0,),tR=(0,),p=(0,0,0),r=(0,0,0),gL=(12,0),gR=(12,0))
curve=fcurva(BASE)
# balanco apoiado de verdade: gira e desce ate o ponto mais baixo daquele lado encostar no chao
YF,YB=co[:,1].min(),co[:,1].max();AG=np.arange(-8,14.01,.1);DZ={}
def gira(a):return R.from_rotvec([-np.radians(a),0,0]),A([0,YB if a>=0 else YF,0])
for s in'LR':
    c=co[dm=='Pod.'+s];l=[]
    for a in AG:q,pv=gira(a);l.append((pv+q.apply(c-pv))[:,2].min())
    DZ[s]=A(l)-c[:,2].min()
def leva(a,s,p):q,pv=gira(a);return q,pv+q.apply(p-pv)-[0,0,np.interp(a,AG,DZ[s])]
def solve(P,t=0,N=1):
    z=A([0,0,float(P['rz'][0])]);Q={'Root':I};X={'Root':z};a={s:float(P['tp'][0]+P['t'+s][0]) for s in'LR'};hb=H['Body'];c=[]
    for s in'LR':Q['Pod.'+s],x=leva(a[s],s,H['Pod.'+s]);X['Pod.'+s]=x+z;c.append(leva(a[s],s,hb+[.13 if s=='L' else -.13,0,0])[1])
    m=(a['L']+a['R'])/2;rol=np.degrees(np.arctan2(c[1][2]-c[0][2],.26));B=gira(m)[0]*E3((0,rol,0));X['Body']=(c[0]+c[1])/2+B.apply(P['p'])+z;Q['Body']=B=B*E3(P['r']);S={}
    for s in'LR':g='Gun.'+s;e=P['g'+s];S[g]=E3((e[0],e[1]*(1 if s=='L' else -1),0));Q[g]=B*S[g];X[g]=X['Body']+B.apply(H[g]-hb)
    return Q,X,S
SEC=[('Gun.L','Body',26,.30,.055,11),('Gun.R','Body',24,.30,.055,11)]  # hastes chicoteiam com o corpo
exec(open(TK+'clipes_tank.py').read())
exec(open(TK+'fx_tank.py').read())
SEC_F={}
for nm in ORDER:
    fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
def quadro(nm,f):
    Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
    for b,p,*_ in SEC:Q[b]=Q[p]*SEC_F[nm][f][b]
    return Q,X
if __name__=='__main__':
    for nm in ORDER:
        mn=9;mx=-9;gm=0
        for f in range(CL[nm][1]+1):
            Q,X=quadro(nm,f);z={b:(X[b]+Q[b].apply(co[dm==b]-H[b]))[:,2]-X['Root'][2] for b in('Pod.L','Pod.R','Body','Gun.L','Gun.R')};mn=min(mn,min(v.min() for v in z.values()));mx=max(mx,max(v.max() for v in z.values()));gm=max(gm,min(z['Pod.L'].min(),z['Pod.R'].min()))
        print(nm,CL[nm][1],'menor altura',round(mn,4),'maior vao sob as esteiras',round(gm,4),'topo',round(mx,3))
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
