# Morphing Jar: solta a fileira de dentes de cima da de baixo (vieram coladas) e reduz para 30 mil triangulos. python prep_jarro.py
import sys;sys.path.insert(0,'/root/w')
from riglib import *
from scipy.spatial import cKDTree
HC=([-100,-92,-87,-80,-70,-60,-55,-50,-45,-40,-25,-10,0,10,25,40,45,50,55,60,70,80,87,92,100],[.028,.030,.036,.044,.055,.0625,.067,.072,.079,.081,.086,.089,.089,.089,.086,.082,.079,.071,.066,.063,.055,.044,.036,.030,.028])
def plano(co,col,F):   # fundo escuro da bandeja: da o eixo da boca do pote
    nf=np.cross(co[F[:,1]]-co[F[:,0]],co[F[:,2]]-co[F[:,0]]);nn=nf/np.maximum(np.linalg.norm(nf,axis=1),1e-12)[:,None];c=co[F].mean(1);m=(col[F].mean(1).max(1)<.12)&(nn[:,2]>.9)&(np.hypot(c[:,0],c[:,1])<.36)&(c[:,2]>.25);N=nf[m].sum(0);N/=np.linalg.norm(N);return N,float(np.median(c[m]@N))
def eixos(co,N,h0):    # U lado, V para a frente ao longo da boca, H altura sobre o fundo; r,a em volta do centro da boca
    U=co[:,0];V=co@A([0,-N[2],N[1]]);H=co@N-h0;return U,V,H,np.hypot(U,V+.095),np.degrees(np.arctan2(U,V+.095))
def dentes(co,col,E,N,h0):
    U,V,H,r,a=eixos(co,N,h0);g=(col[:,1]>col[:,0]*1.02)&(col[:,1]>col[:,2]*1.8)&(r<.245)&(H>.0)&(H<.2)
    q=(H>.0035)&(H<.2)&(r<.242)&(abs(a)<101)&~((abs(a)>86)&(H<.027)&(r>.215))&(np.hypot(U/.21,(V+.17)/.105)>1)
    l=comps(E,q);cn=np.unique(l[g&q]);k=max(cn,key=lambda c:(l==c).sum());return q&(l==k)
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath='jarro/a0.blend');o=bpy.data.objects['Morphing_Jar'];d=np.load('jarro/d.npz');co,col,E,F=[d[k] for k in('co','col','E','F')];N,h0=plano(co,col,F);print('eixo da boca',N.round(4),h0)
    U,V,H,r,a=eixos(co,N,h0);D=dentes(co,col,E,N,h0);hc=np.interp(a,*HC);cen=(co[E[:,0]]+co[E[:,1]])/2
    im=np.where(D)[0];ix=np.full(len(co),-1);ix[im]=np.arange(len(im));e=E[D[E].all(1)];esc_=1-np.clip(col[im].max(1)/.35,0,1);pen=1+12*(esc_[ix[e[:,0]]]+esc_[ix[e[:,1]]])/2
    dh=H[im]-hc[im];K,l,_=rotula(co[im],ix[e],{'cima':dh>.011,'baixo':dh<-.011},pen);cima=np.zeros(len(co),bool);cima[im[l==0]]=True;baixo=D&~cima
    print('dentes',D.sum(),'cima',cima.sum(),'baixo',baixo.sum(),'cima ligado a outra parte',(cima[E[:,0]]&~D[E[:,1]]).sum()+(cima[E[:,1]]&~D[E[:,0]]).sum())
    corta(o,cima,~cima);c1,E1=arr(o);l=comps(E1,np.ones(len(c1),bool));print('pecas',np.unique(l,return_counts=True)[1])
    lb=np.where(cima,1,np.where(baixo,2,0));t=cKDTree(co);w=t.query(c1)[1];L=lb[w];sz=np.bincount(l);pe=np.argsort(-sz)[1];L[l==pe]=1;L[(l!=pe)&(L==1)]=2
    vg=o.vertex_groups.new(name='solto');U1,V1,H1,r1,_=eixos(c1,N,h0);rosto=(r1<.29)&(H1>.012)
    for i in np.where(~rosto)[0]:vg.add([int(i)],1.,'REPLACE')
    bpy.context.view_layer.objects.active=o;o.select_set(True);md=o.modifiers.new('d','DECIMATE');md.vertex_group='solto';md.vertex_group_factor=1.;md.use_collapse_triangulate=True;n0=len(o.data.polygons);md.ratio=.80
    for _ in range(7):
        dg=bpy.context.evaluated_depsgraph_get();k=len(o.evaluated_get(dg).data.polygons);print('  razao',round(md.ratio,4),k)
        if abs(k-29900)<60:break
        md.ratio+=(29900-k)/n0
    bpy.ops.object.modifier_apply(modifier='d');o.vertex_groups.clear()
    for p in o.data.polygons:p.use_smooth=True
    c2,E2=arr(o);L2=L[cKDTree(c1).query(c2)[1]];l=comps(E2,np.ones(len(c2),bool));sz=np.bincount(l);pe=np.argsort(-sz)[1];L2[l==pe]=1;L2[(l!=pe)&(L2==1)]=2
    bm=bmesh.new();bm.from_mesh(o.data);print('v',len(c2),'t',len(o.data.polygons),'bordas',sum(len(e.link_faces)==1 for e in bm.edges),'3+',sum(len(e.link_faces)>2 for e in bm.edges),'pecas',sz[sz>0]);bm.free();print('min',c2.min(0).round(3),'max',c2.max(0).round(3))
    # mancha rosa pintada atras da palpebra de cima: escondida em repouso, viraria uma barbatana quando o olho fecha. usa o vinho escuro da mesma parede
    me=o.data;im=[i for i in bpy.data.images if 'BaseColor' in i.name][0];w_,h_=im.size;px=np.array(im.pixels[:],np.float32).reshape(h_,w_,4);uv=me.uv_layers.active.data;U,V,H,_,_=eixos(c2,N,h0);bons=[];ruins=[]
    for p in me.polygons:
        i=list(p.vertices);u,v,h=U[i].mean(),V[i].mean(),H[i].mean()
        if L2[i].any() or not(abs(u)<.17 and -.33<v<-.20 and .008<h<.135) or np.hypot(u/.205,(v+.17)/.123)<.97:continue
        nn=np.cross(c2[i[1]]-c2[i[0]],c2[i[2]]-c2[i[0]]);nn/=max(np.linalg.norm(nn),1e-12)
        if nn@N>.55:continue
        q=[A(uv[k].uv[:]) for k in p.loop_indices];q.append(np.mean(q,0));k=[px[int(e[1]*h_)%h_,int(e[0]*w_)%w_,:3] for e in q]
        if max(e[0] for e in k)>.085 and h<.104:ruins.append((p,A([u,v,h])))
        elif all(.03<e[0]<.075 for e in k) and .02<h<.09:bons.append((A([u,v,h]),q[-1]))
    T_=cKDTree(A([e[0] for e in bons]))
    for p,c in ruins:
        for k in p.loop_indices:uv[k].uv=bons[T_.query(c)[1]][1]
    print('atras da palpebra: repintadas',len(ruins),'com',len(bons))
    np.savez('jarro/d1.npz',co=c2,col=color(o),E=E2,F=A([p.vertices[:] for p in o.data.polygons]),L=L2,N=N,h0=h0);bpy.ops.wm.save_as_mainfile(filepath='jarro/a.blend')
