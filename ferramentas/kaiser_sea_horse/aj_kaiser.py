import sys;sys.argv=['x','/tmp/z'];exec(open('/root/w/anim_kaiser.py').read().split("if __name__")[0])
from scipy.optimize import minimize

G={g:co[dm==g][::3] for g in('Head','Chest','Hips','Lance','Buckler','Hand.L','Hand.R','Forearm.L','Forearm.R','Pad.L','Pad.R','Toes.L','Toes.R','Foot.L','Foot.R','Shin.L','Shin.R','SkirtF','Skirt.L','Skirt.R','Thigh.L','Thigh.R')}
def hs(P):
    Q,X,S=solve(P)
    for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*S.get(b,I)
    return {g:(X[g]+Q[g].apply(c-H[g]))[:,2].min() for g,c in G.items()}
B0={k:np.atleast_1d(A(v,float)) for k,v in {**BASE,**DWN}.items()}
def mk(v):
    P={k:x.copy() for k,x in B0.items()};P['hp'][2]=v[0];P['hr'][0]=v[1]*100;P['hd'][0]=v[2]*100;P['wL'][:]=v[3:6];P['ld'][2]=v[6];P['wR'][:]=v[7:10];P['fL'][2]=v[10];P['fR'][2]=v[11];P['fLr'][0]=v[12]*100;P['fRr'][0]=v[13]*100;P['sp'][0]=v[14]*100;return P
x0=A([-.34,.80,.62,.315,-.09,.80,.02,-.285,-.10,.80,.02,.02,.72,.72,.06])
def cost(v):
    h=hs(mk(v));c=sum(min(h[g]-.003,0)**2 for g in h)*60+30*((h['Chest']-.006)**2+(h['Lance']-.003)**2+(h['Buckler']-.004)**2+(h['Toes.L']-.002)**2+(h['Toes.R']-.002)**2)+10*(h['Head']-.01)**2+5*(h['Hips']-.03)**2
    return 1000*c+6*((v-x0)**2).sum()
r=minimize(cost,x0,method='Powell',options=dict(maxiter=8,xtol=.002,ftol=1e-4));print(r.fun,r.x.round(3).tolist(),{k:round(float(v),3) for k,v in hs(mk(r.x)).items()})
