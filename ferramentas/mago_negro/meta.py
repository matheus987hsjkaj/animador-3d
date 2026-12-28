# meta.json do alvo: python meta.py GLB SAIDA. O circulo e o selo ficam presos ao mago; a esfera, o rastro e a implosao seguem o alvo
import subprocess,sys,json,os,re
AQ=os.path.dirname(os.path.abspath(__file__));G,S=sys.argv[1:3]
r=subprocess.run([sys.executable,AQ+'/../alvo/alvo.py',G,'0,0.50,2.3',S],capture_output=True,text=True);print(r.stdout[:140],r.stderr)
if r.returncode:sys.exit(1)
sys.argv.append(re.search(r'boca z (\S+)',r.stdout).group(1))
m=json.load(open(S))
for k in[k for k in {**m['weights'],**m['hit']} if k.startswith(('fx_circulo','fx_selo','fx_giro'))]:m['weights'].pop(k,None);m['hit'].pop(k,None);m['chao']=[c for c in m['chao'] if c!=k]
# a esfera carrega acima da cabeca (z perto de 0) e sai da ponta do cajado: o peso so comeca depois da ponta, senao ela se solta do cajado
b0=float(sys.argv[3]);b1=.60;Z=m['target'][2];novo=lambda w:w if w in(0,1) else round(min(1,max(0,(w*.7*(Z-b0)+b0-b1)/(.7*(Z-b1)))),4)
m['weights']={k:[novo(w) for w in v] for k,v in m['weights'].items()};m['weights']={k:v for k,v in m['weights'].items() if max(v)>0};m['chao']=[c for c in m['chao'] if c in m['weights']]
json.dump(m,open(S,'w'));print('seguem o alvo:',len(m['weights']),'pecas; chao',m['chao'])
