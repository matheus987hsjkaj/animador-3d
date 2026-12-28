# procura cotovelo/punho com menos dobra e giro de pulso: python ajusta.py  (usa os quadros de TAR abaixo)
import re,sys
AQ='/home/user/animador-3d/ferramentas/mago_negro';s=open(AQ+'/anim_mago.py').read().split("exec(open(AQ+'/clipes_mago.py')")[0].replace("AQ=os.path.dirname(os.path.abspath(__file__))","pass")
exec(s);exec(open(AQ+'/clipes_mago.py').read())
rng=np.random.default_rng(1)
TAR=[('Attack',38,'R',dict(sd=(.42,-.45,.79))),('Attack',44,'R',dict(sd=(.36,-.10,.93))),('Attack',48,'R',{}),('Attack',48,'L',{}),('Attack',75,'R',{}),('Damage',3,'L',{}),('Damage',16,'L',{}),('Destroy',19,'L',{}),('Destroy',32,'L',{}),('Destroy',50,'L',{}),('Summon',40,'L',{}),('Summon',87,'L',{}),('Defense_Idle',0,'L',{})]
for nm,f,sd,ov in TAR:
    P0=CL[nm][0](f);P0={k:np.atleast_1d(A(v,float)).copy() for k,v in P0.items()}
    for k,v in ov.items():P0[k]=A(v,float)
    ds=['sd'] if sd=='R' else ['fd','pn'];w0=P0['w'+sd].copy();q=1 if sd=='L' else -1
    def custo(P):
        err.clear();Q,X,_=solve(P);e=X['Forearm.'+sd];sh=X['UpperArm.'+sd];b,g=err['punho'+sd],err['giro'+sd]
        d=sum(np.linalg.norm(nz(P[k])-nz(P0[k]))*28 for k in ds);el=Q['Chest'].inv().apply(e-X['Chest'])+H['Chest']
        return max(0,b-25)*1.+max(0,g-40)*.6+np.linalg.norm(P['w'+sd]-w0)*260+d+err['mao'+sd]*600+max(0,.115-el[0]*q)*600+max(0,el[2]-.86)*300+(1-nz(P['e'+sd])[2]*-.2)*3,b,g
    best=(custo(P0),P0);ini=best[0]
    for it in range(1400):
        z=.5 if it<500 else .15;P=dict(best[1]);P['e'+sd]=nz(P['e'+sd]+rng.normal(size=3)*z);P['w'+sd]=P['w'+sd]+rng.normal(size=3)*.02*z*2
        for k in ds:P[k]=nz(P[k]+rng.normal(size=3)*.25*z)
        c=custo(P)
        if c[0]<best[0][0]:best=(c,P)
    P=best[1];print(nm,f,sd,'antes',[round(float(v)) for v in ini],'agora',[round(float(v)) for v in best[0]],{k:tuple(P[k].round(3).tolist()) for k in['w'+sd,'e'+sd]+ds})
