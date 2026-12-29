# Darkfire Soldier: solta as duas ombreiras do corpo, com tampa dos dois lados (embaixo delas fica um ombro de pele). uso: python corte_dfs.py
exec(open('/root/w/s/partes_dfs.py').read())
KS=sorted(set(L));li=[KS.index(k) for k in L]
im=[i for i in bpy.data.images if i.name=='BaseColor'][0];SZ=im.size[0];PX=np.empty(SZ*SZ*4,np.float32);im.pixels.foreach_get(PX);PX=PX.reshape(SZ,SZ,4)
bm=bmesh.new();bm.from_mesh(me);bm.verts.layers.int.new('peca');bm.verts.ensure_lookup_table();pc=bm.verts.layers.int['peca'];uvl=bm.loops.layers.uv.active
for v,k in zip(bm.verts,li):v[pc]=k
OM=[KS.index('OmbL'),KS.index('OmbR')];fl={}
for f in bm.faces:q=[v[pc] for v in f.verts];fl[f]=max(set(q),key=q.count)
for _ in range(10):
    nv={}
    for f in bm.faces:
        q=[fl[g] for e in f.edges for g in e.link_faces if g is not f]
        if q:
            m=max(set(q),key=q.count)
            if m!=fl[f] and q.count(m)>=2:nv[f]=m
    if not nv:break
    fl.update(nv)
for k in range(len(KS)):   # ilhas pequenas passam para o vizinho
    S={f for f in bm.faces if fl[f]==k};pcs=[]
    while S:
        st=[S.pop()];c=[st[0]]
        while st:
            for e in st.pop().edges:
                for g in e.link_faces:
                    if g in S:S.remove(g);st.append(g);c.append(g)
        pcs.append(c)
    pcs.sort(key=len);print(KS[k],[len(c) for c in pcs][-4:])
    for c in pcs[:-1]:
        q=[fl[g] for f in c for e in f.edges for g in e.link_faces if fl[g]!=k]
        if q:
            m=max(set(q),key=q.count)
            for f in c:fl[f]=m
cut=[e for e in bm.edges if len(e.link_faces)==2 and fl[e.link_faces[0]]!=fl[e.link_faces[1]] and (fl[e.link_faces[0]] in OM or fl[e.link_faces[1]] in OM)];nb={}
print('arestas de corte',len(cut),{tuple(sorted((KS[fl[e.link_faces[0]]],KS[fl[e.link_faces[1]]]))) for e in cut})
for e in cut:
    p,q=e.verts;nb.setdefault(p,[]).append(q);nb.setdefault(q,[]).append(p)
for _ in range(4):
    nw={v:v.co*.6+sum((q.co for q in w),v.co*0)/len(w)*.4 for v,w in nb.items() if len(w)==2}
    for v,p in nw.items():v.co=p
bmesh.ops.split_edges(bm,edges=cut)
for f in list(bm.faces):
    for v in f.verts:v[pc]=fl[f]
SK=KS.index('Corpo');dome=bm.verts.layers.int.new('dome');pc=bm.verts.layers.int['peca']
def lacos(k):
    S={e for e in bm.edges if len(e.link_faces)==1 and e.verts[0][pc]==k and abs(e.verts[0].co.x)>.05 and e.verts[0].co.z>.66};o_=[]
    while S:
        e=S.pop();c=[e.verts[0],e.verts[1]]
        while c[-1] is not c[0]:
            q=[e for e in c[-1].link_edges if e in S]
            if not q:break
            e=q[0];S.remove(e);c.append(e.other_vert(c[-1]))
        if c[-1] is c[0]:c.pop()
        o_.append(c)
    return sorted(o_,key=len,reverse=True)
def uvde(alvo):
    b=(9,None);a=A(alvo)
    for f in bm.faces:
        u=sum((l_[uvl].uv for l_ in f.loops),Vector((0,0)))/3;q=PX[int(u.y*SZ)%SZ,int(u.x*SZ)%SZ,:3];d_=float(np.linalg.norm(q-a))
        if d_<b[0]:b=(d_,u)
    return b[1]
uP,uO=uvde(np.median(col[pele&(z>.6)&(z<.72)&(ax>.15)],0)),uvde(np.median(col[esc&pd],0)*.8)
def pinta(f,uv,k):
    for i,l_ in enumerate(f.loops):l_[uvl].uv=uv+Vector((.0006*(i%2),.0006*(i//2)))
    f.smooth=True;f.material_index=0
    for v in f.verts:v[pc]=k
def cap(lp,k,aneis,d,uv,fim):
    c=sum((v.co for v in lp),Vector())/len(lp);d=Vector(d);u=d.normalized();fwd=bm.edges.get((lp[0],lp[1])).link_loops[0].vert is lp[0];ant=lp
    for t,s in aneis:
        an=[]
        for v in lp:w=v.co-c;w=w-u*(w@u)*min(1,t*1.5);nv=bm.verts.new(c+d*t+w*s);nv[dome]=1;an.append(nv)
        for i in range(len(lp)):j=(i+1)%len(lp);q=(ant[i],ant[j],an[j],an[i]);pinta(bm.faces.new(q[::-1] if fwd else q),uv,k)
        ant=an
    a_=bm.verts.new(c+d*fim);a_[dome]=1
    for i in range(len(lp)):j=(i+1)%len(lp);pinta(bm.faces.new((ant[j],ant[i],a_) if fwd else (ant[i],ant[j],a_)),uv,k)
def cor_(u):return PX[int(u.y*SZ)%SZ,int(u.x*SZ)%SZ,:3]
def fora(c):   # texel que nao e pele nem tira azul: resto da cor da ombreira na beira do corte
    mx,mn=float(max(c)),float(min(c));return mx<.34 or (c[0]==max(c) and (mx-mn)/mx>.70 and mx<.62) or ((mx-mn)/max(mx,1e-6)<.35 and mx<.5)
bv={v for e in bm.edges if len(e.link_faces)==1 for v in e.verts if v[pc]==SK and v.co.z>.66};viz={f for v in bv for f in v.link_faces};viz|={g for f in viz for e in f.edges for g in e.link_faces};np_=0
for f in viz:
    c=sum((l_[uvl].uv for l_ in f.loops),Vector((0,0)))/3
    if any(fora(cor_(l_[uvl].uv*.7+c*.3)) for l_ in f.loops) or fora(cor_(c)):np_+=1;pinta(f,uP,SK)
print('faces da beira repintadas de pele',np_)
for k in(SK,*OM):
    for lp in lacos(k):
        c=sum((v.co for v in lp),Vector())/len(lp);q=1 if c.x>0 else -1;N=Vector()
        for a_,b_ in zip(lp,lp[1:]+lp[:1]):N+=(a_.co-c).cross(b_.co-c)
        N.normalize();N*=1 if N.x*q>0 else -1
        print(KS[k],'borda',len(lp),[round(t,3) for t in c],'raio',round(max((v.co-c).length for v in lp),3),round(min((v.co-c).length for v in lp),3),'normal',[round(t,2) for t in N])
        if len(lp)<4:continue
        if len(lp)<12:cap(lp,k,[],(0,0,.0001),lp[0].link_loops[0][uvl].uv.copy(),1.)
        elif k==SK:cap(lp,k,[(.30,.88),(.62,.70),(.86,.45)],N*.032,uP,1.)
        else:cap(lp,k,[(.5,.72)],N*.014,uO,1.)
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
for v in [v for v in bm.verts if not v.link_faces]:bm.verts.remove(v)
bm.to_mesh(me);bm.free();me.validate()
for p in me.polygons:p.use_smooth=True
q=np.zeros(len(me.vertices),int);me.attributes['peca'].data.foreach_get('value',q);d_=np.zeros(len(me.vertices),int);me.attributes['dome'].data.foreach_get('value',d_)
np.savez('/root/w/dfs/pecas.npz',peca=A(KS)[q],dome=d_>0)
for k in('peca','dome'):me.attributes.remove(me.attributes[k])
print('fim',len(me.vertices),len(me.polygons),'bordas abertas',sum(1 for e in me.edges) and None);bpy.ops.wm.save_as_mainfile(filepath='/root/w/dfs/b.blend')
