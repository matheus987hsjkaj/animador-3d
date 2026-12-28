import sys;sys.argv=['x','/tmp/z'];exec(open('/root/w/anim_touro.py').read().split("exec(open('/root/w/fx_touro")[0])
for c in('Attack','Summon','Destroy','Damage'):
    fn,N,_=CL[c];r=[]
    for f in range(0,N+1,2):
        Q,X,S=solve(fn(f),f,N);q=Q['Forearm.L'].inv()*Q['Hand.L'];z_=(X['Axe']+Q['Axe'].apply(AX[::4]-H['Axe']))[:,2].min()-X['Root'][2];r.append(f"{f}:{np.degrees(np.linalg.norm(q.as_rotvec())):.0f}/{z_:.2f}")
    print(c,' '.join(r))
