# Morphing Jar: gira para a frente = -y, assenta o aro da base no chao, escala e solda. python classes_jarro.py
import sys;sys.path.insert(0,'/root/w')
from riglib import *
ESC=.97
def le():
    bpy.ops.wm.open_mainfile(filepath='jarro/bruto.blend');o=[x for x in bpy.data.objects if x.type=='MESH'][0]
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
    im=[i for i in bpy.data.images if i.size[0]][0];im.name='Jarro_BaseColor';im.scale(1024,1024);im.pack();o.name=o.data.name='Morphing_Jar'
    m=o.data.materials[0];m.name='Jarro_Corpo';nt=m.node_tree;b=nt.nodes['Principled BSDF']
    for l in list(b.inputs['Normal'].links):nt.nodes.remove(l.from_node)
    print('material',{k:round(b.inputs[k].default_value,3) for k in('Roughness','Metallic','Specular IOR Level')});return o
if __name__=='__main__':
    o=le();bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.triangulate(bm,faces=bm.faces);bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if len(e.link_faces)==1],sides=12);bmesh.ops.triangulate(bm,faces=bm.faces)
    print('bordas que sobraram',sum(len(e.link_faces)==1 for e in bm.edges))
    co=A([v.co for v in bm.verts]);co=np.c_[co[:,1],-co[:,0],co[:,2]]
    # aro de apoio: ponto mais baixo em cada direcao, por iteracao ate o plano parar
    S=np.eye(3)
    for _ in range(12):
        c=co@S.T;c0=(c.max(0)+c.min(0))/2;a=np.degrees(np.arctan2(c[:,0]-c0[0],c[:,1]-c0[1]))//10;p=A([c[a==k][c[a==k][:,2].argmin()] for k in np.unique(a)]);X=np.c_[p[:,:2],np.ones(len(p))];g=np.linalg.lstsq(X,p[:,2],rcond=None)[0];t=np.arctan(g[1]);D=A([[1,0,0],[0,np.cos(-t),-np.sin(-t)],[0,np.sin(-t),np.cos(-t)]]);S=D@S
    c=co@S.T;print('inclinacao tirada (graus)',np.degrees(np.arctan2(S[2,1],S[2,2])).round(2),'folga do aro ate o plano',(p[:,2]-X@g).round(3).tolist())
    r=c[:,2]<c[:,2].min()+.03;ce=(c[r].max(0)+c[r].min(0))/2;c-=[ce[0],ce[1],c[:,2].min()];c*=ESC;print('centro',ce,'min',c.min(0).round(3),'max',c.max(0).round(3))
    for v,q in zip(bm.verts,c):v.co=q
    bm.to_mesh(o.data);bm.free()
    for p in o.data.polygons:p.use_smooth=True
    co,E=arr(o);F=A([p.vertices[:] for p in o.data.polygons]);np.savez('jarro/d.npz',co=co,col=color(o),E=E,F=F);bpy.ops.wm.save_as_mainfile(filepath='jarro/a0.blend')
