# meta.json: gera com o alvo.py do padrao e deixa os efeitos presos a mao seguirem o corpo (filhos do Root), senao se soltam dela no salto
import subprocess,sys,json
subprocess.run([sys.executable,'alvo/alvo.py','out/1_Normal_Sagan.glb','0,0.4,2.3','corpo=24,38,54,72'],check=True)
m=json.load(open('out/meta.json'))
for k in('fx_brilho','fx_corte0','fx_corte1','fx_corte2','fx_corte3'):m['weights'].pop(k,None);m['hit'].pop(k,None);m['chao']=[c for c in m['chao'] if c!=k]
json.dump(m,open('out/meta.json','w'))
