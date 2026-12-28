# meta.json do alvo: python meta.py GLB SAIDA. O que nasce na boca fica preso ao monstro; a bola, o rastro, as chamas e a fumaca seguem o alvo
import subprocess,sys,json,os
AQ=os.path.dirname(os.path.abspath(__file__));G,S=sys.argv[1:3]
r=subprocess.run([sys.executable,AQ+'/../alvo/alvo.py',G,'0,0.42,2.3',S],capture_output=True,text=True);print(r.stdout,r.stderr)
if r.returncode:sys.exit(1)
m=json.load(open(S))
for k in[k for k in m['weights'] if k.startswith(('fx_carga','fx_boca','fx_puxa','fx_olho'))]:m['weights'].pop(k);m['hit'].pop(k,None);m['chao']=[c for c in m['chao'] if c!=k]
json.dump(m,open(S,'w'));print('seguem o alvo',sorted(m['weights']),'chao',m['chao'])
