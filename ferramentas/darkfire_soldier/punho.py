# mostra para onde a lamina pode apontar em cada pose sem forcar o punho: python punho.py '{"POSE ou CLIPE:q":[sd desejado]}' (melhor cabo e o fio que sai dele)
import sys,os,json
os.environ['SEMFX']='1';AV=sys.argv;sys.argv=['x','/tmp/z'];exec(open('/root/w/s/anim_dfs.py').read().split("if __name__")[0])
ax=FA0['L'];e1=nz(cruz3(ax,[0,0,1.]));e2=cruz3(ax,e1)
for k,al in json.loads(AV[1]).items():
    if ':' in k:c,f=k.split(':');P=CL[c][0](float(f))
    else:P=pz(globals()[k])
    for eL in [None]+[(.85,.45,-.1),(.6,.8,0),(.95,0,-.2),(.5,.2,-.8),(.9,.1,.4),(.3,.9,-.2)]:
        if eL:P['eL']=A(eL,float)
        err.clear();Q,X,_=solve(P);u=nz(X['Forearm.L']-X['UpperArm.L']);f=nz(X['Hand.L']-X['Forearm.L']);hx=nz(cruz3(u,f));qf=R.from_matrix(quad3(f,hx)@MF0['L'])
        r=[]
        for tw in range(-70,71,10):
            for a in range(0,43,14):
                for ph in range(0,360,45):
                    if a==0 and ph:continue
                    q=qf*R.from_rotvec(ax*np.radians(tw))*R.from_rotvec((e1*np.cos(np.radians(ph))+e2*np.sin(np.radians(ph)))*np.radians(a));d=q.apply(D0);r.append((float(d@nz(al))-.0009*abs(tw)-.0012*a,tw,a,d.round(2).tolist(),q.apply(N0).round(2).tolist()))
        r.sort(key=lambda v:-v[0]);print(k,eL,'cotovelo',X['Forearm.L'].round(2),'mao',X['Hand.L'].round(2));[print('   ',*q) for q in (r[0],next(v for v in r if abs(v[1]-r[0][1])>25))]
