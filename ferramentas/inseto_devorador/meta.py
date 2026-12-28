# meta.json do alvo (corpo a corpo) com o alvo.py do padrao. O rastro e o brilho da lamina ficam presos ao corpo, senao se soltam dela no salto
import subprocess,sys,json,os
AQ=os.path.dirname(os.path.abspath(__file__));G,S=sys.argv[1:3]
subprocess.run([sys.executable,AQ+'/../alvo/alvo.py',G,'0,0.55,2.3',S,'corpo=23,37,58,73'],check=True)
m=json.load(open(S))
for k in[k for k in {**m['weights'],**m['hit']} if k.startswith(('fx_brilho','fx_corte'))]:m['weights'].pop(k,None);m['hit'].pop(k,None);m['chao']=[c for c in m['chao'] if c!=k]
json.dump(m,open(S,'w'));print('presos ao corpo; seguem o alvo:',list(m['weights']))
