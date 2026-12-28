# tranco por osso entre meios quadros: python pulo.py [clipe] -> maiores giros por meio quadro
import sys,os;os.environ['SEMFX']='1';C=sys.argv[1:];sys.argv=['x','/tmp/z'];exec(open('/root/w/anim_versago.py').read().split("def prepara()")[0])
for c in C or ORDER:
    fn,N,_=CL[c];ant=None;r=[]
    for i in range(2*N+1):
        Q,X,S=solve(fn(i/2),i/2,N)
        if ant:r+=[(round(float(np.degrees(np.linalg.norm((Q[b]*ant[0][b].inv()).as_rotvec()))),1),b,i/2) for b in Q]
        ant=(Q,X)
    r.sort(reverse=True);s=set();o_=[]
    for x in r:
        if x[1] not in s:s.add(x[1]);o_.append(x)
    print('GIRO',c,o_[:7])
