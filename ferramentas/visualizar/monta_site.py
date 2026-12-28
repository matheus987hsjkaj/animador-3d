# monta uma copia do Monster Motion Lab (site do dono) com um modelo dentro, aberto no Idle. uso: python monta_site.py SITE.html modelo.glb "Nome" saida.html
import sys,base64,re
SITE,GLB,NOME,OUT=sys.argv[1:5];s=open(SITE,encoding='utf8').read()
def troca(a,b):
    global s;assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
desc=f'Visualizador 3D com {NOME} ja carregado: gire, aproxime, escolha um dos 7 clipes de animacao, mude a velocidade ou solte outro arquivo GLB, FBX ou ZIP. Visual escuro com painel lateral.'
troca('<title>Monster Motion Lab — Visualizador 3D</title>',f'<title>{NOME} — Monster Motion Lab</title>\n<meta name="claude:search" content="{desc}">\n<script>window.createImageBitmap=undefined; // texturas por <img>, que funciona tambem dentro da pagina publicada</script>')
# enquadra pelo corpo: os efeitos e o escudo ficam longe na pose de repouso e jogariam a camera para tras
troca('let e=new ln().setFromObject(s);','let e=new ln;s.traverse(o=>{(o.isMesh||o.isPoints||o.isLine)&&!/^(FX_|Shield)/.test(o.name)&&e.expandByObject(o)}),e.isEmpty()&&e.setFromObject(s);')
b=base64.b64encode(open(GLB,'rb').read()).decode();arq=NOME.lower()+'.glb'
i=s.rindex('</body>')
s=s[:i]+f'''<script id="modelo-embutido" type="application/octet-stream">{b}</script>
<script type="module">
// abre o modelo embutido pela mesma entrada de arquivo da pagina e comeca no Idle
const t=atob(document.getElementById('modelo-embutido').textContent),u=new Uint8Array(t.length);for(let i=0;i<t.length;i++)u[i]=t.charCodeAt(i);
const sel=document.getElementById('clip'),ob=new MutationObserver(()=>{{const o=[...sel.options].find(o=>/\\bIdle \\(/.test(o.textContent)&&!/Defense/.test(o.textContent));if(o){{ob.disconnect();sel.value=o.value;sel.dispatchEvent(new Event('change'))}}}});
ob.observe(sel,{{childList:true}});
const d=new DataTransfer();d.items.add(new File([u],{arq!r}));const f=document.getElementById('file');f.files=d.files;f.dispatchEvent(new Event('change'));
</script>
'''+s[i:]
open(OUT,'w',encoding='utf8').write(s);print(OUT,round(len(s)/1e6,2),'MB')
