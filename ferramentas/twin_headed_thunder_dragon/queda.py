# procura a pose caida do Destroy com as juntas das pernas perto do repouso: python queda.py semente segundos mL mR
import sys;sd,SG,m0,m1=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4])
src=open('/root/w/aj.py').read().split('def cost(P)')[0];sys.argv=['aj','gemeo','DWN','0'];exec(src)
J=[k+'.'+s for s in'LR' for k in('Thigh','Shin','Foot')];rv={}
VAR=dict(hp=[.012,.015,.012],hr=[4,4,4],ch=[3,2,3],h=[5,5,6],j=.5,u=3,mL=9,mR=9,fL=[.03,.03,.0001],fR=[.03,.03,.0001],fLr=[.001,9],fRr=[.001,9])
P0={**P0,'mL':A([m0]),'mR':A([m1])}
def rel(P):
    Q,X,S=solve(P);return A([np.degrees((Q[PAR[j]].inv()*Q[j]).magnitude()) for j in J]),max(abs(np.linalg.norm(X['Foot.'+s]-X['Shin.'+s])-ln('Shin.'+s,'Foot.'+s)) for s in'LR')
def cost(P):
    p=pele(P);c=cruz(p);e=np.maximum(c-b0-3,0);r,_=rel(P);z=p[:,2];t=z[np.isin(dm,['Hips','Tail01','Tail02'])].min();q=z[dm=='Jaw'].min()
    return np.sqrt(e).sum()+.12*np.maximum(r-32,0).sum()+500*max(-z.min()-.004,0)+60*max(t-.03,0)+60*max(q-.01,0)+30*abs(P['fL'][0])+30*abs(P['fR'][0])*0+.02*(abs(P['fLr'][1])+abs(P['fRr'][1]))+.03*np.abs(P['hr'][:3]).sum()+.05*np.abs(P['h'][1:]).sum(),c,r,t,q
g=np.random.default_rng(sd);b=P0;cb=cost(P0);t0=time.time();sig=1.
while time.time()-t0<SG:
    P={k:v.copy() for k,v in b.items()}
    for k in VAR:
        if g.random()<.4:P[k]=P[k]+g.normal(size=P[k].shape)*A(VAR[k])*sig
    P['j']=np.clip(P['j'],-17,-14);c=cost(P)
    if c[0]<cb[0]:b,cb=P,c;sig=min(sig*1.25,1.5)
    else:sig=max(sig*.98,.1)
print('Q',round(float(cb[0]),2),'cruz',{'x'.join(q):int(v) for q,v in zip(PR,cb[1]) if v},'juntas',cb[2].round().tolist(),'tronco',round(float(cb[3]),3),'queixo',round(float(cb[4]),3));print('QP',','.join(f"{k}=({','.join(str(round(float(x),3)) for x in b[k])}{',' if len(b[k])==1 else ''})" for k in VAR))
