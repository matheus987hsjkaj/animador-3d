# meta.json do alvo: python meta.py GLB SAIDA. O que nasce na boca fica preso ao monstro; a bola, o rastro, as chamas e a fumaca seguem o alvo
import subprocess,sys,json,os,re
AQ=os.path.dirname(os.path.abspath(__file__));G,S=sys.argv[1:3]
r=subprocess.run([sys.executable,AQ+'/../alvo/alvo.py',G,'0,0.42,2.3',S],capture_output=True,text=True);print(r.stdout,r.stderr)
if r.returncode:sys.exit(1)
m=json.load(open(S))
for k in[k for k in m['weights'] if k.startswith(('fx_carga','fx_boca','fx_puxa','fx_olho','fx_aura','fx_vento','fx_nevoa','fx_anel2'))]:m['weights'].pop(k);m['hit'].pop(k,None);m['chao']=[c for c in m['chao'] if c!=k]
# nada segue o alvo antes do disparo, e a bola so comeca a desviar depois da boca
q=json.load(open('/root/w/red/alvo.json'));Z=m['target'][2];b0=float(re.search(r'boca z (\S+)',r.stdout).group(1));b1=max(b0,q['z']+.03)
novo=lambda w:w if w in(0,1) else round(min(1,max(0,(w*.7*(Z-b0)+b0-b1)/(.7*(Z-b1)))),4)
m['weights']={k:[0 if f<q['T0'] else novo(w) for f,w in enumerate(v)] for k,v in m['weights'].items()};TI=q['T0']+q['V'];wb=[0 if f<q['T0'] else round(min(1,max(0,(q['z']+(Z-q['z'])*min((f-q['T0']+.4)/q['V'],1)-b1)/(.7*(Z-b1)))),4) for f in range(len(m['weights']['fx_bola']))]   # rastro, fitas e halo andam presos na bola, senao se soltam dela com alvo perto ou longe
for k in ('fx_bola','fx_halo','fx_rastro','fx_fita0','fx_fita1'):m['weights'][k]=wb
m['weights']={k:v for k,v in m['weights'].items() if max(v)>0};m['chao']=[c for c in m['chao'] if c in m['weights']]
json.dump(m,open(S,'w'));print('seguem o alvo',sorted(m['weights']),'chao',m['chao'])
