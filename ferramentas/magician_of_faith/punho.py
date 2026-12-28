# acha pulso e cotovelo esquerdos com menos dobra e giro para as poses principais
import sys;sys.argv=['x','/tmp/z'];exec(open('/root/w/anim_fe.py').read().split("CL=desvia(CL,DV)")[0])
rng=np.random.default_rng(3)
def nota2(P):
    err.clear();solve(P);return err['punho'],err['giro'],err['maoL']
for nm,B_ in(('RECUO',{**ALTO,**RECUO}),('GOLPE',GOLPE),('APOIO',APOIO),('JOELHO',JOELHO),('MEIO',{**CAIDO,**D2(hp=(0,-.05,-.262),hr=(46,0,0),ch=(7,0,0),aw=(50,0,-4),wL=(.175,-.14,.76))})):
    P0={k:np.atleast_1d(A(v,float)) for k,v in {**BASE,**B_,'pl':(0,)}.items()};w0,e0=P0['wL'].copy(),P0['eL'].copy()
    def c(w,e):
        p,g,m=nota2({**P0,'wL':w,'eL':e});return max(p-35,0)**2+.35*max(g-30,0)**2+4e6*max(m,0)**2+9e4*((w-w0)**2).sum()+250*((e-e0)**2).sum(),p,g,m
    b=(c(w0,e0),w0,e0);i0_=b[0]
    for k in range(500):
        s=.05*(1-k/500)+.004;w=b[1]+rng.normal(size=3)*s;e=nz(b[2]+rng.normal(size=3)*s*8);r=c(w,e)
        if r[0]<b[0][0]:b=(r,w,e)
    print(nm,'antes',np.round(i0_[1:],1),'depois',np.round(b[0][1:],3),'wL',b[1].round(3),'eL',b[2].round(2))
