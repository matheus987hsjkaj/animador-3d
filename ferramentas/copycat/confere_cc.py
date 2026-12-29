# conferencia do Copycat, tudo em paralelo: python confere_cc.py SAIDA(sem extensao) PASTA -> medidas, folha.jpg e closes.jpg; sai com 1 se algo FALHOU
import sys,os,re,json,subprocess as sp,ast
from concurrent.futures import ThreadPoolExecutor
F,D=sys.argv[1:3];os.makedirs(D,exist_ok=True);PY=sys.executable;B=os.path.abspath(F+'.blend');E={**os.environ,'T':'1','S':'8'};R=lambda *a:sp.run([PY,*map(str,a)],capture_output=True,text=True,env=E)
N=dict(Idle=120,Summon=92,Attack=90,Defense=30,Defense_Idle=60,Damage=36,Destroy=96);bad=[]
def falha(c,t):
    if c:bad.append(t);print('FALHOU:',t)
J={'glb':lambda:R('glbcheck.py',F+'.glb'),'salto':lambda:R('salto.py',F+'.glb'),'chao':lambda:R('chao.py',B,'Copycat'),'esc':lambda:R('esc.py',B,'Copycat')}
J['colr']=lambda:R('colr.py',B,2)
im=[]
for c,n in N.items():
    k=12 if c in('Attack','Summon','Destroy') else 6
    for y in(25,-70,165):
        v=[dict(a=c,f=round(n*i/(k-1)),y=y,d=2.7 if c!='Attack' else 3.4,t=[0,-.25 if c=='Attack' else 0,.45],u=.3) for i in range(k)];p=f'{D}/{c}_{y}.jpg';im.append(p);J[p]=lambda p=p,v=v:R('ren.py',B,p,300,280,json.dumps(v),12)
with ThreadPoolExecutor(4) as ex:O=dict(zip(J,ex.map(lambda f:f(),J.values())))
for k in('glb','salto','chao','esc','colr'):
    o='\n'.join(l for l in O[k].stdout.splitlines() if not re.match(r'^\d\d:|Info|Read',l));print(o);falha(O[k].returncode!=0 or not o,k+' nao rodou '+O[k].stderr[-300:])
g=O['glb'].stdout
for c,n in N.items():m=re.search(rf'^{c} ([\d.]+) s canais que faltam (\d+) efeito aceso na ponta (.*)$',g,re.M);falha(not m or abs(float(m[1])*30-n)>.5 or m[2]!='0' or m[3]!='[]',f'clipe {c} no glb')
for l in O['salto'].stdout.splitlines():
    q=ast.literal_eval(l[l.index('['):]) if l.startswith('SALTO') else [];falha(q and q[0][0]>.05,'efeito salta '+l)
for l in O['chao'].stdout.splitlines():
    if l.startswith('CHAO'):
        c=l.split()[1];z=float(re.search(r'menor z \(([-\d.]+)',l)[1]);falha(z<-.03,f'{c} fura o chao {z}');s=re.search(r'deslizes (\[.*?\]) tranco',l)[1]
        if c!='Summon':falha(s!='[]',f'{c} desliza {s}')   # no Summon ele sobe girando, de proposito
    if l.startswith('TROCAS'):
        v=[float(x) for x in re.findall(r'(?:Idle|DefIdle|ini|fim) (-?[\d.]+)',l)];falha(max(v)>1e-3,'troca com salto '+l);t=re.findall(r'z max (-?[\d.]+)',l);falha(max(map(float,t))>=0,'topo aparece no fim do Destroy ou no inicio do Summon')
for m in re.findall(r'menor folga \(([-\d.]+)',O['esc'].stdout):falha(float(m)<.064,'escudo perto demais')
from PIL import Image
a=[Image.open(p) for p in im if os.path.exists(p)];falha(len(a)!=len(im),'imagens');w=max(i.width for i in a);S=Image.new('RGB',(w,sum(i.height for i in a)));y=0
for i in a:S.paste(i,(0,y));y+=i.height
S.save(D+'/folha.jpg',quality=85);print('RESULTADO','FALHOU' if bad else 'ok',len(bad));sys.exit(1 if bad else 0)
