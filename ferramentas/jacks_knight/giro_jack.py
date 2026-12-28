# saltos de rotacao entre quadros vizinhos, por osso (graus): python giro.py
import os,sys;os.environ['SEMFX']='1';sys.argv=['x','/tmp/z'];exec(open('/root/w/anim_jack.py').read().split("if __name__")[0])
for c,(fn,N,_) in CL.items():
    A_={}
    for f in range(N+1):
        Q,X,S=solve(fn(f),f,N)
        for b in('UpperArm.R','Forearm.R','Hand.R','UpperArm.L','Forearm.L','Shield','Thigh.L','Thigh.R','Shin.L','Shin.R'):
            if b in A_:q,L=A_[b];L.append((round(float(np.degrees(np.linalg.norm((q.inv()*Q[b]).as_rotvec())))),f))
            else:L=[]
            A_[b]=(Q[b],L)
    print(c,{b:max(L) for b,(q,L) in A_.items() if max(L)[0]>25})
