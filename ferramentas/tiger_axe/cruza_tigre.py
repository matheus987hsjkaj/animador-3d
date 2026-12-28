# por clipe, a cada 2 quadros: cruzamentos, punho, giro, cotovelo para fora, velocidade maxima dos canais. python cruza_tigre.py CLIPE
exec(open('/root/w/pele_tigre.py').read())
exec('def ext'+open('/root/w/aj_tigre.py').read().split('def ext')[1].split('def cost')[0])
nm=_av[1];fn,N,loop=CL[nm];l=[];SF=mola(solve,fn,N,loop,SEC);mx={};el={'L':[],'R':[]};pu={}
for f in range(0,N+1,int(os.environ.get('PASSO','2'))):
    err.clear();P=fn(f);Q,X,S=solve(P,f,N);e=dict(err);c=cruz(pele(P,f,N,SF[f]))-C0_
    for i,v in enumerate(c):
        if v>mx.get(PRS[i],(9,0))[0]:mx[PRS[i]]=(int(v),f)
    for s in'LR':
        a,b=ext(X,Q,s)
        if a>25 and b>15:el[s].append((f,round(float(b))))
        for k in('punho'+s,'g'+s,'mao'+s,'p'+s):
            v=abs(float(e.get(k,0)))
            if v>pu.get(k,(0,0))[0]:pu[k]=(round(v,2),f)
print(nm,'CRUZA',{a+'-'+b:v for (a,b),v in sorted(mx.items(),key=lambda t:-t[1][0])});print('   cotovelo p/ fora',el,'max',pu)
