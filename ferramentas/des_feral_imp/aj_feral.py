import sys;sys.argv=['x','/tmp/z'];exec(open('/root/w/anim_feral.py').read().split("if __name__")[0])
from scipy.optimize import minimize
G={g:co[dm==g][::3] for g in('Jaw','Head','Hand.L','Forearm.L','Hand.R','Fingers.R','Forearm.R','Chest','Neck2','Hips','Thigh.L','Thigh.R','Shin.L','Shin.R','UpperArm.L','UpperArm.R')}
def hs(P):
    Q,X,_=solve(P);return {g:(X[g]+Q[g].apply(c-H[g]))[:,2].min() for g,c in G.items()}
B0={k:np.atleast_1d(A(v,float)) for k,v in {**BASE,**DWN}.items()}
def mk(v):
    P={k:x.copy() for k,x in B0.items()};P['h'][0]=v[0];P['n'][0]=v[1];P['aR'][0]=v[2];P['eR'][0]=v[3];P['gR'][0]=v[4];P['aL'][0]=v[5];P['eL'][0]=v[6];P['sp'][0]=v[7];P['ch'][0]=v[8];P['hr'][0]=v[9];P['hp'][2]=v[10];return P
x0=A([-30,-28,-135,5,22,-45,-60,6,-6,66.,-.295])
def cost(v):
    h=hs(mk(v));c=60*(h['Jaw']-.0)**2+60*(min(h['Head']-.03,0))**2+40*(min(h['Hand.R'],h['Fingers.R'])-.004)**2+40*(h['Hand.L']-.004)**2+30*sum(min(h[g]-.012,0)**2 for g in('Forearm.L','Forearm.R','Chest','Neck2','UpperArm.L','UpperArm.R'))+12*(h['Chest']-.02)**2+20*sum(min(h[g]-.004,0)**2 for g in('Hips','Thigh.L','Thigh.R','Shin.L','Shin.R'))
    return 1000*c+.0009*((v-x0)**2).sum()
r=minimize(cost,x0,method='Powell',options=dict(maxiter=12,xtol=.05,ftol=1e-4));print(r.fun,r.x.round(3).tolist(),{k:round(float(v),3) for k,v in hs(mk(r.x)).items()})
