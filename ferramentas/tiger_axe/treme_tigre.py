# tranco: aceleracao relativa de cada junta (posicao), quadro a quadro, para achar solavanco. python treme_tigre.py
exec(open('/root/w/pele_tigre.py').read())
for nm,(fn,N,_) in CL.items():
    X_=[];
    for f in range(N+1):
        Q,X,S=solve(fn(f),f,N);X_.append([X['Hand.R'],X['Hand.R']+Q['Hand.R'].apply(PONTA-H['Hand.R']),X['Forearm.R'],X['Hand.L'],X['Forearm.L'],X['Head']])
    a=A(X_);v=np.diff(a,axis=0);j=np.linalg.norm(np.diff(v,axis=0),axis=2);s=np.linalg.norm(v,axis=2);r=[]
    for k,n_ in enumerate(('maoR','ponta','cotR','maoL','cotL','cab')):
        q=j[:,k]/(.012+.5*(s[1:,k]+s[:-1,k]));i=np.argsort(-q)[:3];r.append((n_,[(int(t)+1,round(float(q[t]),1),round(float(j[t,k]),3)) for t in i]))
    print('TREME',nm,r)
