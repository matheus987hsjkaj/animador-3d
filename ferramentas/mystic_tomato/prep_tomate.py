# corta os dentes de cima que vieram colados na lingua, poe na escala do jogo e reduz para 30 mil triangulos. python prep_tomate.py
import sys;sys.path.insert(0,'/root/w')
from riglib import *
ESC=.92
bpy.ops.wm.open_mainfile(filepath='tomate/b0.blend');o=bpy.data.objects['Mystic_Tomato'];d=np.load('tomate/d.npz');p_=np.load('tomate/p.npz');co0,col,E=d['co'],d['col'],d['E'];r,g,b=col.T;x,y,z=co0.T;K=list(p_['K']);l=p_['l']
# dente = cor de dente, crescida pelo pedaco escuro da ponta
m=(b>r*.72)&(g>r*.5)&(y<0)&(z<.50)&(z>.12)&(l!=K.index('lingua'));lb=comps(E,m)
cima=np.zeros(len(co0),bool);baixo=cima.copy()
for k in np.unique(lb[m]):
    q=m&(lb==k)
    if q.sum()<15:continue
    if co0[q,2].max()>.40:cima|=q
    else:baixo|=q
rosa=(b>r*.42)&(g<r*.35)&(r>.12)&(z<.45)&(y<-.10)&(z<.345);ling=(l==K.index('lingua'))|rosa
ling&=~cima
# a cor escura faz o calombo da lingua passar por ponta de dente: devolve para a lingua o que esta abaixo do ponto mais fino
for _ in range(1):
    e=E[(cima[E[:,0]]&ling[E[:,1]])|(cima[E[:,1]]&ling[E[:,0]])];cg=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(co0),len(co0))),False)[1];us=[co0[np.unique(e[cg[e[:,0]]==k])] for k in np.unique(cg[e[:,0]])]
    pts=np.array([q.mean(0) for q in us]);gr=[];
    for q in pts:
        if not any(np.linalg.norm(q[:2]-h[:2])<.03 for h in gr):gr.append(q)
    for q in gr:
        d_=np.hypot(x-q[0],y-q[1]);best=None
        for zc in np.arange(q[2]-.006,q[2]+.030,.003):   # largura da ponta em cada altura
            k=cima&(d_<.030)&(abs(z-zc)<.004)
            if k.sum()>=3:
                w_=np.ptp(co0[k,0])+np.ptp(co0[k,1])
                if best is None or w_<best[0]:best=(w_,zc)
        k=cima&(d_<.045)&(z<best[1]);cima&=~k;ling|=k;sl_=~cima&~ling&~baixo&(d_<.030)&(abs(z-best[1])<.030);ling|=sl_&(z<best[1]);cima|=sl_&(z>=best[1]);print('sem dono',sl_.sum());print('ponta',q.round(3),'corte em z',round(float(best[1]),3),'largura',round(float(best[0]),3),'devolvidos',k.sum())
print('cima',cima.sum(),'baixo',baixo.sum(),'lingua',ling.sum())
e=E[(cima[E[:,0]]&ling[E[:,1]])|(cima[E[:,1]]&ling[E[:,0]])];print('ligacoes dente de cima x lingua',len(e),co0[e].mean(1).round(3)[::6].tolist())
e2=E[(cima[E[:,0]]&baixo[E[:,1]])|(cima[E[:,1]]&baixo[E[:,0]])];print('cima x baixo',len(e2),co0[e2].mean(1).round(3)[::4].tolist())
if __name__=='__main__' and 'so_ver' not in sys.argv:
    corta(o,cima,ling);
    # alisa o calombo que a ponta do dente deixou na lingua
    cN,EN=arr(o);from scipy.spatial import cKDTree as KD
    nv=np.load('tomate/novo.npy');li=ling[KD(nv).query(cN)[1]];alvo=np.zeros(len(cN),bool);dd=KD(nv[np.unique(e)]).query(cN)[0];alvo=li&(dd<.040);print('alisados',alvo.sum())
    MM=coo_matrix((np.ones(2*len(EN)),(np.r_[EN[:,0],EN[:,1]],np.r_[EN[:,1],EN[:,0]])),(len(cN),len(cN))).tocsr();gg=np.maximum(A(MM.sum(1)).ravel(),1)
    for _ in range(25):cN[alvo]=(.4*cN+.6*(MM@cN)/gg[:,None])[alvo]
    o.data.vertices.foreach_set('co',cN.ravel());o.data.update()
    # onde o dente tapava, a pintura da lingua ficou cinza: usa a cor boa mais perto
    me=o.data;im=[i for i in bpy.data.images if 'BaseColor' in i.name][0];w_,h_=im.size;px=np.array(im.pixels[:],np.float32).reshape(h_,w_,4);uv=me.uv_layers.active.data;ce=[];uc=[];cr=[];perto=[]
    dc=KD(nv[np.unique(e)]).query(cN)[0]
    for p in me.polygons:
        if all(li[v] for v in p.vertices):q=np.mean([uv[i].uv[:] for i in p.loop_indices],0);ce.append(cN[list(p.vertices)].mean(0));uc.append(q);cr.append(px[int(q[1]*h_)%h_,int(q[0]*w_)%w_,:3]);perto.append((p.index,min(dc[v] for v in p.vertices)))
    ce,uc,cr=A(ce),A(uc),A(cr);boa=(cr[:,2]>cr[:,0]*.40)&(cr[:,1]<cr[:,0]*.36)&(cr.max(1)>.30);ruim=(cr[:,2]>cr[:,0]*.72)&(cr[:,1]>cr[:,0]*.5)&(A([q[1] for q in perto])<.045)&(ce[:,2]>.30);T_=KD(ce[boa])
    for i in np.where(ruim)[0]:
        u_=uc[boa][T_.query(ce[i])[1]]
        for j in me.polygons[perto[i][0]].loop_indices:uv[j].uv=u_
    print('faces da lingua repintadas',ruim.sum())
    # mancha dourada no fundo da boca (folha pintada por engano pelo Tripo, aparece quando a boca abre): usa o vermelho escuro vizinho
    bo=(l==K.index('boca'))|(l==K.index('pele'))|(l==K.index('dente'));bo=bo[KD(nv).query(cN)[1]];ce=[];uc=[];cr=[];ii=[]
    for p in me.polygons:
        c=cN[list(p.vertices)].mean(0)
        if c[1]>.16 or c[1]<-.30 or abs(c[0])>.33 or not .12<c[2]<.52:continue
        if np.dot(np.cross(cN[p.vertices[1]]-cN[p.vertices[0]],cN[p.vertices[2]]-cN[p.vertices[0]]),c-A([0,.02,.34]))>0 and c[1]<-.22:continue
        q=np.mean([uv[i].uv[:] for i in p.loop_indices],0);ce.append(c);uc.append(q);cr.append(px[int(q[1]*h_)%h_,int(q[0]*w_)%w_,:3]);ii.append(p.index)
    ce,uc,cr=A(ce),A(uc),A(cr);ouro=((cr[:,0]>.22)&(cr[:,1]>cr[:,0]*.42)&(cr[:,2]<cr[:,0]*.80))|((cr[:,1]>cr[:,0]*.8)&(cr[:,2]<cr[:,1]*.75)&(cr.max(1)>.08));esc_=(cr[:,0]<.40)&(cr[:,1]<cr[:,0]*.30)&(cr[:,2]<cr[:,0]*.35)&(cr[:,0]>.10);T_=KD(ce[esc_])
    print('faces douradas dentro da boca',ouro.sum(),ce[ouro].min(0).round(2),ce[ouro].max(0).round(2))
    for i in np.where(ouro)[0]:
        u_=uc[esc_][T_.query(ce[i])[1]]
        for j in me.polygons[ii[i]].loop_indices:uv[j].uv=u_
    co,E1=arr(o);u,c=np.unique(comps(E1,np.ones(len(co),bool)),return_counts=True);print('pecas depois do corte',c)
    for v in o.data.vertices:v.co=v.co*ESC
    bpy.context.view_layer.objects.active=o;o.select_set(True);md=o.modifiers.new('d','DECIMATE');md.ratio=29900/len(o.data.polygons);md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
    for p in o.data.polygons:p.use_smooth=True
    # sobra da mancha dourada e clara atras da lingua, ja na malha reduzida
    me=o.data;uv=me.uv_layers.active.data;cs=lambda q:px[int(q[1]*h_)%h_,int(q[0]*w_)%w_,:3];bons=[];ruins=[]
    for p in me.polygons:
        c=np.mean([me.vertices[v].co[:] for v in p.vertices],0)
        if not(abs(c[0])<.25 and -.245<c[1]<.10 and .10<c[2]<.40):continue
        us=[A(uv[i].uv[:]) for i in p.loop_indices];us.append(np.mean(us,0));K_=[cs(q) for q in us];gold=any(k[0]>.20 and k[1]>k[0]*.40 and k[2]<k[0]*.80 for k in K_) or any(k[1]>k[0]*.8 and k[2]<k[1]*.75 and k.max()>.08 for k in K_);claro=abs(c[0]+.02)<.075 and c[1]>-.22 and any(k.min()>.18 for k in K_)
        if gold or claro:ruins.append((p,c))
        elif all(.10<k[0]<.40 and k[1]<k[0]*.30 and k[2]<k[0]*.35 for k in K_):bons.append((c,us[-1]))
    T_=KD(A([b_[0] for b_ in bons]))
    for p,c in ruins:
        for j in p.loop_indices:uv[j].uv=bons[T_.query(c)[1]][1]
    print('segunda passada',len(ruins),'faces, com',len(bons),'boas')
    co,E1=arr(o);bm=bmesh.new();bm.from_mesh(o.data);print('v',len(co),'t',len(o.data.polygons),'bordas',sum(len(e.link_faces)==1 for e in bm.edges),'3+',sum(len(e.link_faces)>2 for e in bm.edges));bm.free();print('min/max',co.min(0).round(3),co.max(0).round(3))
    np.savez('tomate/d1.npz',co=co,col=color(o),E=E1,F=np.array([p.vertices[:] for p in o.data.polygons]));bpy.ops.wm.save_as_mainfile(filepath='tomate/a.blend')
