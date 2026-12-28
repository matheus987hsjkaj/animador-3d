# separa o modelo em pecas por cor, dobras e distancia na malha. grava velho/partes.npz
import sys;sys.path.insert(0,'/root/w')
from riglib import *
import colorsys
D_=sys.argv[1] if len(sys.argv)>1 else 'velho';NM='Old_Vindictive_Magician'
bpy.ops.wm.open_mainfile(filepath=D_+'/a.blend');o=bpy.data.objects[NM];d=np.load(D_+'/d.npz');co,E,col,F=d['co'],d['E'],d['col'],d['F'];n=len(co);x,y,z=co.T
h,s,v=A([colorsys.rgb_to_hsv(*c) for c in col]).T
M_=dict(verde=(h>.36)&(h<.50)&(s>.25)&(v>.2),azul=(h>.52)&(h<.68)&(s>.40)&(v>.10),cinza=(s<.38)&(v>.12)&(v<.5),ouro=(h>.05)&(h<.14)&(s>.5)&(v>.35),verm=((h<.05)|(h>.955))&(s>.6)&(v>.3),vinho=((h>.80)&(h<=.955))&(s>.4)|((h>.93)|(h<.03))&(v<=.3)&(s>.35))
cls=np.zeros(n,int)
for i,m in enumerate(M_.values(),1):cls[(cls==0)&m]=i
K={k:cls==i for i,k in enumerate(M_,1)}
near=lambda p,r:np.linalg.norm(co-p,axis=1)<r
q=abs(x)
# dobra concava entre faces: barreira entre pecas
P=co[F];fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);fn/=np.maximum(np.linalg.norm(fn,axis=1),1e-12)[:,None];fcn=P.mean(1);ad={}
for i,t in enumerate(F):
    for a,b in((0,1),(1,2),(2,0)):ad.setdefault((min(t[a],t[b]),max(t[a],t[b])),[]).append(i)
conc=np.zeros(len(E))
for i,(a,b) in enumerate(E):
    f=ad.get((min(a,b),max(a,b)),[])
    if len(f)==2:
        u=fcn[f[1]]-fcn[f[0]]
        if fn[f[0]]@u>0:conc[i]=np.arccos(np.clip(fn[f[0]]@fn[f[1]],-1,1))
pen=1+14*np.clip((conc-.25)/.7,0,1)+7*((cls[E[:,0]]!=cls[E[:,1]])&(cls[E]>0).all(1)&~((K['ouro']|K['verm'])[E].all(1)))
S={}
S['cajado']=K['verde']&(x<-.10)|(x<-.20)&(z>.80)&(y<-.18)
ax=np.median(co[K['verde']&(z>.60)&(z<.70)],0);print('cajado',ax)
S['maoR']=K['ouro']&(x<-.17)&(z>.51)&(z<.64)&(y<-.215)
S['maoL']=K['ouro']&(x>.14)&(y<-.285)&(z>.45)
S['anteL']=K['verm']&(x>.205)&(y<-.18)&(y>-.255)&(z>.48)&(z<.65);S['anteR']=K['verm']&(x<-.18)&(y<-.15)&(y>-.21)&(z>.46)&(z<.62)
S['bracoL']=K['vinho']&(x>.14)&(y<-.05)&(z>.55)&(z<.70);S['bracoR']=K['vinho']&(x<-.14)&(y<-.05)&(z>.55)&(z<.70)
for s_,m in(('L',x>0),('R',x<0)):S['ombro'+s_]=(K['verm']|K['ouro'])&m&(q>.175)&(z>.665)&(z<.79)&(y<-.02)&(y>-.18)
S['capuz']=(K['verm']|K['ouro'])&(((z>.80)&(y<-.05)&(q<.14))|((q>.05)&(q<.11)&(y<-.18)&(z<.56)&(z>.46)))
S['peito']=(K['verm'])&(q<.05)&(z>.48)&(z<.62)&(y<-.10)
S['rosto']=K['ouro']&(q<.055)&(y<-.235)&(z>.66)&(z<.80)|K['cinza']&(q<.09)&(y<-.18)&(z>.66)&(z<.86)
S['casco']=(K['verm']|K['ouro'])&(y>.06)&(z>.75);S['bolsa']=K['azul']&(y>.255)&(z>.42)&(q<.15)
S['capa']=K['azul']&((z<.30)|(q>.24)&(z<.60)&(y<.1))
S['tasset']=(K['verm']|K['ouro'])&(z<.44)&(z>.30)&(y<-.05)&(q>.08)&(q<.22)
S['manto']=K['vinho']&(z<.40)
Kn,l,Ds=rotula(co,E,S,pen)
for i,k in enumerate(Kn):l[S[k]]=i;print(k,S[k].sum(),(l==i).sum(),co[l==i].min(0).round(2),co[l==i].max(0).round(2))
np.savez(D_+'/partes.npz',l=l,K=A(Kn),cls=cls,co=co)
if __name__=='__main__':
    cr=[colorsys.hsv_to_rgb((i*.381)%1,.5+.5*(i%2),1-.45*(i%3)/2) for i in range(len(Kn))];a=o.data.color_attributes.new('w','FLOAT_COLOR','POINT')
    for i in range(n):a.data[i].color=(*cr[l[i]],1)
    m=bpy.data.materials.new('l');t=m.node_tree;e=t.nodes.new('ShaderNodeAttribute');e.attribute_name='w';t.links.new(e.outputs['Color'],t.nodes['Principled BSDF'].inputs['Base Color']);o.data.materials[0]=m;bpy.ops.wm.save_as_mainfile(filepath='/root/w/velho/cls.blend')
