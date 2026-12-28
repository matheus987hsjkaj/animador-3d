# compara o modelo que chegou (cima) com o arredondado (baixo), de frente, de lado e de costas: python antes_depois.py saida.jpg
import subprocess,sys,json
from PIL import Image,ImageDraw,ImageFont
import bpy
bpy.ops.wm.open_mainfile(filepath='tomate/a0.blend');o=bpy.data.objects['Mystic_Tomato'];o.scale=(.92,)*3;bpy.ops.wm.save_as_mainfile(filepath='tomate/cmp_a.blend')
V=[dict(y=0),dict(y=90),dict(y=180),dict(y=25,u=.9)];W,H=520,520
for a,b in(('tomate/cmp_a.blend','tomate/ca.jpg'),('tomate/a.blend','tomate/cb.jpg')):subprocess.run([sys.executable,'olha.py',a,b,str(W),str(H),json.dumps([{**v,'d':2.35,'t':[0,.02,.46],'u':v.get('u',.12)} for v in V]),'4'],stdout=-3,stderr=-3)
S=Image.new('RGB',(W*4,2*H+90),'white');D=ImageDraw.Draw(S);f=ImageFont.load_default(30)
for i,(p,t) in enumerate((('tomate/ca.jpg','ANTES: como veio'),('tomate/cb.jpg','DEPOIS: arredondado'))):
    im=Image.open(p)
    for k in range(4):c=im.crop((k*W,0,k*W+W,H));ImageDraw.Draw(c).rectangle((0,0,90,20),fill=c.getpixel((120,8)));S.paste(c,(k*W,i*(H+45)+45))
    D.text((14,i*(H+45)+5),t,fill='black',font=f)
S.save(sys.argv[1],quality=90)
