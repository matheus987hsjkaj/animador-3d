# sequencia de chaves da espada sem forcar o punho nem cruzar o cabo no braco: python junta.py JSON ; [[nome, {"P":"CLIPE:q ou POSE","sd":..,"se":..,"w":..,"r":..}], ...] cada chave parte da junta da anterior
import sys,os,json
os.environ['SEMFX']='1';AV=sys.argv;sys.argv=['x','/tmp/z'];exec(open('/root/w/s/anim_dfs.py').read().split("if __name__")[0])
g=np.random.default_rng(3);L1,L2=ln('UpperArm.L','Forearm.L'),ln('Forearm.L','Hand.L');ax=FA0['L'];solve({**pz(BASE),'uj':A([0.])});ant=list(JT_);print('BASE rj',np.round(ant,1).tolist())
rq=lambda r:R.from_rotvec(ax*np.radians(r[0]))*R.from_rotvec(np.radians(A(r[1:])))
e1=nz(cruz3(ax,[0,0,1.]));e2=cruz3(ax,e1)
for nm,o_ in json.loads(AV[1]):
    k=o_['P']
    if ':' in k:c,q_=k.split(':');P=CL[c][0](float(q_))
    else:P=pz(globals()[k])
    P['uj']=A([0.]);sd,se=nz(o_['sd']),nz(o_['se']);w0=A(o_['w']);r_=o_.get('r',.05);pj=o_.get('pj',.35);best=[];qa=rq(ant)
    for i in range(260):
        P['wL']=w0+g.uniform(-1,1,3)*r_;P['eL']=nz(g.normal(size=3)+A(o_.get('el',[.5,0,0])));d=np.linalg.norm(P['wL']-H['UpperArm.L'])
        if d>L1+L2+.012 or d<.10:continue
        Q,X,_=solve(P);u=nz(X['Forearm.L']-X['UpperArm.L']);f=nz(X['Hand.L']-X['Forearm.L']);qf=R.from_matrix(quad3(f,nz(cruz3(u,f)))@MF0['L']);e=Q['Chest'].inv().apply(X['Forearm.L']-X['Chest'])+H['Chest'];pen=(50 if e[0]<.10 else 0)+(60 if e[1]>.12 else 0)
        for j in range(36):
            tw=g.uniform(-75,75);ph=g.uniform(0,2*pi);am=g.uniform(0,46);dv=(e1*np.cos(ph)+e2*np.sin(ph))*am;q=qf*rq([tw,*dv]);q2=livra(q,X['Hand.L'],-f)
            lv=np.degrees(np.linalg.norm((q2*q.inv()).as_rotvec()));a1=np.degrees(np.arccos(np.clip(q.apply(D0)@sd,-1,1)));a2=np.degrees(np.arccos(np.clip(q.apply(N0)@se,-1,1)));dj=np.degrees(np.linalg.norm((rq([tw,*dv])*qa.inv()).as_rotvec()))
            best.append((a1+.3*a2+pj*dj+3*max(lv-3,0)+pen,round(a1),round(a2),round(dj),P['wL'].round(3).tolist(),P['eL'].round(2).tolist(),[round(float(v),1) for v in(tw,*dv)],q.apply(D0).round(2).tolist(),q.apply(N0).round(2).tolist(),'cot',e.round(2).tolist()))
    best.sort(key=lambda v:v[0]);print(nm);[print('  ',round(b[0],1),*b[1:]) for b in best[:3]];ant=best[0][6]
