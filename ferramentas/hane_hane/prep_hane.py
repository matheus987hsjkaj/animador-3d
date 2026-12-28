# Hane-Hane: tira migalhas soltas, solta os dois punhos do cabo (vieram fundidos), completa o cabo por dentro deles e reduz para 30 mil triangulos. python prep_hane.py
import sys;sys.path.insert(0,'/root/w')
from riglib import *
from scipy.spatial import cKDTree
MU=A([.1305,-.0766,-.1031]);UX=A([.6629,-.0651,.7458]);UX/=np.linalg.norm(UX)   # eixo do cabo, medido por fatias
SUBE=.545;ESC=1.                                                                    # flutua: ponta mais baixa a 0,10 da carta
e1=np.cross(UX,[0,1,0]);e1/=np.linalg.norm(e1);e2=np.cross(UX,e1);RC=.0170                 # raio do cabo e centro medido por circulo em cada fatia
def cen(t):return np.interp(t,[-.37,-.21,-.07,.07,.11],[-.009,-.005,-.0006,-.0042,-.0028]),np.interp(t,[-.37,-.21,-.07,.07,.11],[.0006,.0027,.0023,.0027,.0027])
def cabo(co):q=co-MU;t=q@UX;c1,c2=cen(t);a=q@e1-c1;b=q@e2-c2;return t,np.hypot(a,b)
MAO={'R':(-.346,-.226),'L':(-.062,.054)}   # trecho do cabo que cada punho cobre
def punhos(co,l8):
    t,r=cabo(co);h={}
    for s,(a,b) in MAO.items():h[s]=l8&(r<.115)&(((t>a+.004)&(t<b-.004))|((t>a-.05)&(t<b+.05)&(r>RC+.0022)))
    return h,t,r
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath='hane/a0.blend');o=bpy.data.objects['Hane_Hane']
    co,E=arr(o);l=comps(E,np.ones(len(co),bool));u,c=np.unique(l,return_counts=True);fica=u[c>1000];print('pecas grandes',len(fica),'migalhas',len(u)-len(fica),'com',c[c<=1000].sum(),'vertices; a maior mede',max(np.ptp(co[l==k],axis=0).max() for k in u[c<=1000]).round(4))
    bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(~np.isin(l,fica))[0]],context='VERTS');uvl=bm.loops.layers.uv.active;bd=[e for e in bm.edges if len(e.link_faces)==1];print('bordas abertas',len(bd),'tampas',tampa(bm,uvl,bd,0));bm.to_mesh(o.data);bm.free()
    co,E=arr(o);col=color(o);l=comps(E,np.ones(len(co),bool));sz=np.bincount(l);ma=l==np.argsort(-sz)[1]
    h,t,r=punhos(co,ma)
    # punho: tudo do trecho que nao e a lamina, menos a pele do cabo nas duas pontas
    H_={}
    for s,(a,b) in MAO.items():
        m=h[s];azul=(col[:,2]>col[:,0]*1.02)|(col[:,1]>col[:,0]*1.05);m=m&~azul;lb=comps(E,m);k=np.bincount(lb[m]).argmax();H_[s]=m&(lb==k);print('punho',s,H_[s].sum(),'t',t[H_[s]].min().round(3),t[H_[s]].max().round(3),'r max',r[H_[s]].max().round(3))
    t0=t
    for s in 'RL':
        cN,_=arr(o);ix=cKDTree(co).query(cN);ok=ix[1];near=ix[0]<1e-4;a_=np.zeros(len(cN),bool);a_[near]=H_[s][ok[near]];
        # tampas criadas no corte anterior ficam com o lado delas
        resto=~a_;corta(o,a_,resto,0)
    cN,EN=arr(o);l=comps(EN,np.ones(len(cN),bool))
    for k in np.unique(l):q=l==k;tt=cabo(cN[q])[0];print('  peca',k,q.sum(),'t',tt.min().round(3),tt.max().round(3))
    # cabo por dentro dos punhos: cilindro da mesma grossura
    me=o.data;tn,rn=cabo(cN);bm=bmesh.new();bm.from_mesh(me);uvl=bm.loops.layers.uv.active;bm.verts.ensure_lookup_table()
    alvo=np.where((tn>-.19)&(tn<-.12)&(rn<.022))[0];uvs=[lp[uvl].uv.copy() for i in alvo for lp in bm.verts[i].link_loops]
    im=[i for i in bpy.data.images if 'BaseColor' in i.name][0];w_,h_=im.size;px=np.array(im.pixels[:],np.float32).reshape(h_,w_,4);cs=A([px[int(q.y*h_)%h_,int(q.x*w_)%w_,:3] for q in uvs]);md_=np.median(cs,0);uv0=uvs[int(np.abs(cs-md_).sum(1).argmin())];print('cor do cabo',md_.round(3))
    for s,(a,b) in MAO.items():
        V=[]
        for t_ in np.linspace(a-.004,b+.004,4):c1,c2=cen(t_);c=MU+UX*t_+e1*c1+e2*c2;V.append([bm.verts.new(c+(e1*np.cos(g)+e2*np.sin(g))*RC*.992) for g in np.arange(14)*2*np.pi/14])
        for j in range(3):
            for i in range(14):
                f=bm.faces.new((V[j][i],V[j][(i+1)%14],V[j+1][(i+1)%14],V[j+1][i]));f.smooth=True
                for q in f.loops:q[uvl].uv=uv0
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bm.to_mesh(me);bm.free()
    for v in me.vertices:v.co=v.co*ESC;v.co.z+=SUBE
    vg=o.vertex_groups.new(name='solto');nv=len(me.vertices);[vg.add([i],1.,'REPLACE') for i in range(nv-2*56)]
    bpy.context.view_layer.objects.active=o;o.select_set(True);md=o.modifiers.new('d','DECIMATE');md.use_collapse_triangulate=True;md.vertex_group='solto';md.vertex_group_factor=1.;n0=len(me.polygons);md.ratio=29900/n0
    for _ in range(6):
        k=len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons)
        if abs(k-29900)<60:break
        md.ratio+=(29900-k)/n0
    bpy.ops.object.modifier_apply(modifier='d');o.vertex_groups.clear()
    for p in o.data.polygons:p.use_smooth=True
    c2,E2=arr(o);l=comps(E2,np.ones(len(c2),bool));bm=bmesh.new();bm.from_mesh(o.data);print('v',len(c2),'t',len(o.data.polygons),'pecas',np.unique(l,return_counts=True)[1],'bordas',sum(len(e.link_faces)==1 for e in bm.edges),'3+',sum(len(e.link_faces)>2 for e in bm.edges));bm.free();print('min',c2.min(0).round(3),'max',c2.max(0).round(3))
    np.savez('hane/d1.npz',co=c2,col=color(o),E=E2,F=A([p.vertices[:] for p in o.data.polygons]),l=l);bpy.ops.wm.save_as_mainfile(filepath='hane/a.blend')
