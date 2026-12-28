# folhas de quadros: python folha.py arquivo.blend prefixo '{"Clipe":[quadros]}' yaw dist alvo_z  -> prefixo_Clipe.jpg (4 processos)
import sys,json,subprocess,os
F,PR,J=sys.argv[1:4];J=json.loads(J);YS=[float(v) for v in (sys.argv[4] if len(sys.argv)>4 else '25').split(',')];D=float(sys.argv[5]) if len(sys.argv)>5 else 2.9;Z=float(sys.argv[6]) if len(sys.argv)>6 else .48
W,H=os.environ.get('WH','380x400').split('x');q=[]
for c,fs in J.items():
    L=[dict(a=c,f=f,y=y,d=D,t=[0,float(os.environ.get('TY','0')),Z],u=float(os.environ.get('U','.45'))) for y in YS for f in fs];q.append([sys.executable,'/root/w/ren.py',F,f'{PR}_{c}.jpg',W,H,json.dumps(L),str(min(len(fs),int(os.environ.get("C","5"))))])
run=[]
env={**os.environ,'T':'1'}
while q or run:
    while q and len(run)<4:run.append(subprocess.Popen(q.pop(0),env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
    run[0].wait();run=[p for p in run if p.poll() is None]
