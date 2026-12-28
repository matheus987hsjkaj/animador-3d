# meta.json do alvo: python meta.py GLB SAIDA. Corpo a corpo; vento do salto, brilho das garras seguem o corpo, o resto segue o alvo
import subprocess,sys,json,os
AQ=os.path.dirname(os.path.abspath(__file__));G,S=sys.argv[1:3]
r=subprocess.run([sys.executable,AQ+'/../alvo/alvo.py',G,'0,0.42,2.3',S,'corpo=26,41,58,77'],capture_output=True,text=True);print(r.stdout,r.stderr)
if r.returncode:sys.exit(1)
m=json.load(open(S))
for k in[k for k in m['weights'] if k.startswith(('fx_vento','fx_garra'))]:m['weights'].pop(k);m['hit'].pop(k,None);m['chao']=[c for c in m['chao'] if c!=k]
json.dump(m,open(S,'w'));print('seguem o alvo',sorted(m['weights']),'chao',m['chao'],'hit',m['hit'])
