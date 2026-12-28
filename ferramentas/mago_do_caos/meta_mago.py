# meta.json do Mago do Caos: usa o alvo.py do padrao e refaz os pesos, porque a esfera cresce presa ao cajado (as faiscas da carga enganam o calculo automatico).
# Ate o disparo tudo fica preso ao monstro; no voo a esfera inteira (miolo, raios, rastro) anda com um peso so; no estouro tudo vale 1. uso: python meta_mago.py monstro.glb
import subprocess,sys,json,os
import numpy as np
AQ=os.path.dirname(os.path.abspath(__file__));GLB=sys.argv[1];FIRE,HITF=47,56;TZ=2.3
subprocess.run([sys.executable,AQ+'/../alvo/alvo.py',GLB,f'0,0.42,{TZ}'],check=True)
p=os.path.join(os.path.dirname(os.path.abspath(GLB)),'meta.json');m=json.load(open(p));n=len(m['yaw'])
import struct
b=open(GLB,'rb').read();k=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+k]);ac=g['accessors'];at=next(a for a in g['animations'] if a['name']=='Attack');no=next(i for i,x in enumerate(g['nodes']) if x['name']=='fx_miolo')
def dado(i):
    a=ac[i];v=g['bufferViews'][a['bufferView']];q={'SCALAR':1,'VEC3':3}[a['type']];return np.frombuffer(b,'<f4',a['count']*q,28+k+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,q)
s=next(at['samplers'][c['sampler']] for c in at['channels'] if c['target']['node']==no and c['target']['path']=='translation');t=np.rint(dado(s['input'])[:,0]*30).astype(int);z=np.interp(range(n),t,dado(s['output'])[:,2])
assert abs(z[HITF]-TZ)<.02,'FALHOU: a esfera nao chega ao alvo no quadro %d'%HITF
w=np.zeros(n);w[FIRE:HITF]=np.clip((z[FIRE:HITF]-z[FIRE])/(.8*(TZ-z[FIRE])),0,1);w[HITF:]=1
presos=('fx_circulo','fx_joia','fx_brilho1','fx_onda2');nomes=[x['name'] for x in g['nodes'] if x.get('name','').startswith('fx_')]
m['weights']={q:[round(float(v),4) for v in w] for q in nomes if q.startswith(('fx_miolo','fx_esfera','fx_brilho0','fx_clarao','fx_raio','fx_faisca','fx_onda0','fx_onda1'))}
m['hit']={'fx_miolo':HITF};m['chao']=['fx_onda1'];json.dump(m,open(p,'w'));print('ok',len(m['weights']),'efeitos seguem o alvo; disparo z',round(float(z[FIRE]),2),'pesos no voo',w[FIRE:HITF+1].round(2).tolist())
