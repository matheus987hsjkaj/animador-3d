# todas as conferencias de uma vez, em paralelo: python confere.py saida(sem extensao) malha colX.sh [pasta]
# medidas: cruzamentos, pes, loops, trocas, folga do escudo e o .glb; imagens: PASTA/folha.jpg (7 clipes) e PASTA/closes.jpg (varios angulos)
import sys,subprocess as sp,os,json,re,struct,time,shlex
from concurrent.futures import ThreadPoolExecutor
F,MN,COL=sys.argv[1:4];D=sys.argv[4] if len(sys.argv)>4 else os.path.dirname(F) or '.';PY=sys.executable;W=os.path.dirname(os.path.abspath(__file__));t0=time.time();B=F+'.blend'
s=open(COL).read();G=re.search(r"G='(.*?)'",s).group(1);P=re.search(r"P='(.*?)'",s).group(1);C=['Attack','Idle','Destroy','Summon','Defense_Idle','Damage','Defense']
b=open(F+'.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);ac=j['accessors'];dur={a['name']:round(max(ac[q['input']]['max'][0] for q in a['samplers'])*30) for a in j['animations']}
def bv(i):
    a=ac[i];v=j['bufferViews'][a['bufferView']];k={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];o=28+n+v.get('byteOffset',0)+a.get('byteOffset',0);return struct.unpack(f"<{a['count']*k}f",b[o:o+4*k*a['count']]),k
ruim=0
for a in j['animations']:
    for q in a['samplers']:
        if q.get('interpolation')=='STEP':x,k=bv(q['output']);ruim+=any(abs(v-x[i%k])>1e-5 for i,v in enumerate(x))
EX=sorted(set(dur)-set(C));C+=EX   # clipe extra (ex.: Flute) entra em todas as conferencias
tr=sum(ac[p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives'])
print('GLB',round(len(b)/1e6,1),'MB',tr,'tris',dur,'faltam',sorted(set(C)-set(dur)),'STEP que variam',ruim)
R=lambda *a,**k:sp.run([PY,*a],capture_output=True,text=True,cwd=W if k.get('w') else None,env={**os.environ,'T':'1','S':k.get('S','6')})
ab=lambda p:os.path.abspath(p)
def lin(r,*k):
    o=[l for l in r.stdout.splitlines() if l.startswith(k)];return o or ['FALHOU: '+(r.stderr.strip().splitlines() or ['sem saida'])[-1]]
J=[lambda c=c:lin(R(W+'/col.py',B,MN,G,P,c),'COL') for c in C]+[lambda:lin(R(W+'/chao.py',B,MN),'CHAO','TROCAS'),lambda:lin(R(W+'/esc.py',B,MN),'ESC')]
YW=float(os.environ.get('YAW','30'));DS=float(os.environ.get('DIST','3.7'));fr=lambda c,k:[round(dur[c]*i/(k-1)) for i in range(k)]
ims=[]
for c in C:
    k=12 if c=='Attack' or c in EX else 6;v=[dict(a=c,f=f,y=YW+(25 if c=='Attack' else 0),d=DS*(1.25 if c=='Attack' else 1),t=[0,-.3 if c=='Attack' else 0,.45]) for f in fr(c,k)]
    for i in range(0,k,6):p=f'{D}/_f{len(ims):02d}.jpg';ims.append(p);J.append(lambda p=p,v=v[i:i+6]:R(W+'/ren.py',B,p,'300','290',json.dumps(v),'6') and [])
cl=[]
for i,(c,q) in enumerate((('Idle',.2),('Attack',.28),('Attack',.6),('Defense',.5),('Defense_Idle',.3),('Damage',.12),('Destroy',.55),('Summon',.62),*[(c,q) for c in EX for q in(.2,.45,.67)])):
    v=[dict(a=c,f=round(dur[c]*q),y=y,d=DS*.62,t=[0,-.08,.5],u=u) for y,u in((15,.1),(100,.2),(-150,.7))];p=f'{D}/_c{i}.jpg';cl.append(p);J.append(lambda p=p,v=v:R(W+'/ren.py',B,p,'420','390',json.dumps(v),'3',S='8') and [])
with ThreadPoolExecutor(os.cpu_count() or 4) as ex:
    for r in ex.map(lambda f:f(),J):
        for l in r:print(l)
from PIL import Image
def junta(ps,out,cols):
    ps=[p for p in ps if os.path.exists(p)];a=[Image.open(p).convert('RGB') for p in ps]
    if not a:print('FALHOU: sem imagens');return
    w,h=max(i.width for i in a),max(i.height for i in a);o=Image.new('RGB',(w*cols,h*-(-len(a)//cols)))
    for i,q in enumerate(a):o.paste(q,(i%cols*w,i//cols*h))
    o.save(out,quality=88);[os.remove(p) for p in ps]
junta(ims,D+'/folha.jpg',1);junta(cl,D+'/closes.jpg',2);print('tempo',round(time.time()-t0),'s')
