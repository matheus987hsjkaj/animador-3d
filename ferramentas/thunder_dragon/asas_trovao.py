# Thunder Dragon: fecha os rasgos da membrana das asas. Projeta cada asa no seu plano, acha os furos, troca o trecho rasgado por
# uma membrana lisa de duas faces e pinta esse trecho em espaco livre do atlas, com a cor da membrana em volta. Chamado por rig_trovao1.py
from riglib import *
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from scipy import ndimage as nd
from scipy.signal import fftconvolve
from scipy.sparse.linalg import spsolve
PXH=.002;RAIO_=12;MEIA=.0012;FOLGA=.0010;ZC={1:.70,2:.74}   # tamanho do pixel, meia espessura da membrana, folga, altura maxima do furo por asa
def disco(r):y,x=np.mgrid[-r:r+1,-r:r+1];return x*x+y*y<=r*r+.5
def harmonico(M,K,V):
    """preenche V (...,c) em M a partir dos pixels conhecidos K"""
    U=M&~K;ix=-np.ones(M.shape,int);ix[U]=np.arange(U.sum());P=np.argwhere(U);r=[];c=[];d=np.zeros(len(P));b=np.zeros((len(P),V.shape[-1]))
    for q in((1,0),(-1,0),(0,1),(0,-1)):
        T=P+q;ok=(T>=0).all(1)&(T<M.shape).all(1);i=np.where(ok)[0];T=T[i];k=K[tuple(T.T)]&M[tuple(T.T)];u=U[tuple(T.T)]
        np.add.at(d,i[k|u],1);r+=i[u].tolist();c+=ix[tuple(T[u].T)].tolist();np.add.at(b,i[k],V[tuple(T[k].T)])
    n=len(P);L=diags(d+1e-9)-coo_matrix((np.ones(len(r)),(r,c)),(n,n));o=V.copy();o[~M]=0
    if n:o[tuple(P.T)]=np.asarray(spsolve(L.tocsc(),b)).reshape(n,-1)
    return o
def contornos(G,nv=.5):   # marching squares: lacos fechados em coordenada de pixel
    sg={};H=G-nv;I_,J_=np.where((np.minimum.reduce([H[:-1,:-1],H[1:,:-1],H[1:,1:],H[:-1,1:]])<=0)&(np.maximum.reduce([H[:-1,:-1],H[1:,:-1],H[1:,1:],H[:-1,1:]])>0))
    for i,j in zip(I_,J_):
        q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];p=[]
        for a,b in((0,1),(1,2),(2,3),(3,0)):
            x,y=H[q[a]],H[q[b]]
            if (x>0)!=(y>0):t=x/(x-y);p.append((tuple(sorted((q[a],q[b]))),(q[a][0]+(q[b][0]-q[a][0])*t,q[a][1]+(q[b][1]-q[a][1])*t),x>0))
        for k in range(0,len(p)-1,2):sg.setdefault(p[k][0],[]).append(p[k+1]);sg.setdefault(p[k+1][0],[]).append(p[k])
    vis=set();L=[]
    for s in sg:
        if s in vis:continue
        lp=[];c=s;ant=None
        while c not in vis:
            vis.add(c);nx=[e for e in sg[c] if e[0]!=ant];ant,e=c,nx[0];lp.append(e[1]);c=e[0]
        L.append(A(lp))
    return L
def rdp(p,e):
    if len(p)<3:return p
    a,b=p[0],p[-1];d=b-a;n=np.linalg.norm(d);w=p-a;k=abs(d[0]*w[:,1]-d[1]*w[:,0])/n if n>1e-9 else np.linalg.norm(w,axis=1);i=k.argmax()
    return np.r_[rdp(p[:i+1],e)[:-1],rdp(p[i:],e)] if k[i]>e else np.r_[a[None],b[None]]
def fecha(o,l):
    """o: malha ja reduzida; l: rotulo por vertice (1 asa esquerda, 2 asa direita). devolve o rotulo por vertice da malha nova"""
    me=o.data;co,_=arr(o);F=A([p.vertices[:] for p in me.polygons]);U=np.zeros(len(me.loops)*2);me.uv_layers.active.data.foreach_get('uv',U);U=U.reshape(-1,3,2)
    ims={k:[i for i in bpy.data.images if t in i.name.split('_')[-1]][0] for k,t in(('cor','BaseColor'),('nor','Normal'),('mr','Roughness'))};N=ims['cor'].size[0];PX={}
    for k,i in ims.items():a=np.empty(N*N*4,np.float32);i.pixels.foreach_get(a);PX[k]=a.reshape(N,N,4)
    from PIL import Image,ImageDraw
    nf=np.cross(co[F[:,1]]-co[F[:,0]],co[F[:,2]]-co[F[:,0]]);nf/=np.linalg.norm(nf,axis=1)[:,None]+1e-12
    apaga=np.zeros(len(F),bool);NV=[];NF_=[];NU=[];NL_=[];FILA=[]
    for w in(1,2):
        fi=np.where((l[F]==w).all(1))[0];f=F[fi];v=np.unique(f);c=co[v].mean(0);n=np.linalg.svd(co[v]-c,full_matrices=False)[2][2];n=-n if n[1]>0 else n;b=A([0,0,1.])-n*n[2];b/=np.linalg.norm(b);a=np.cross(b,n);a=-a if a[0]<0 else a
        P=np.c_[(co-c)@a,(co-c)@b,(co-c)@n];lo=P[v,:2].min(0)-.03;D=np.ceil((P[v,:2].max(0)+.03-lo)/PXH).astype(int);bv=BVHTree.FromPolygons(co.tolist(),f.tolist());Z=np.full((*D,2),np.nan);C=np.zeros((*D,6))
        for i in range(D[0]):
            for j in range(D[1]):
                q=c+a*(lo[0]+i*PXH)+b*(lo[1]+j*PXH)
                for s,sg in((0,1),(1,-1)):
                    r=bv.ray_cast(Vector(q+n*.5*sg),Vector(-n*sg))
                    if r[0] is None:break
                    Z[i,j,s]=sg*(.5-r[3]);k=fi[r[2]];T=co[F[k]];M=np.linalg.lstsq(np.r_[T.T,np.ones((1,3))],np.r_[A(r[0]),1],rcond=None)[0];u=M@U[k];C[i,j,3*s:3*s+3]=PX['cor'][int(u[1]*N)%N,int(u[0]*N)%N,:3]
        from scipy.spatial import cKDTree
        ou=(l!=w)&(l!=0)&np.isin(np.arange(len(l)),F[(l[F]==w).any(1)&(l[F]!=w).any(1)]);longe=cKDTree(co[ou]).query(co)[0]>.022   # nao tira nada junto da raiz da asa
        S=~np.isnan(Z).any(-1);alt=(c+b*lo[1])[2]+np.arange(D[1])*PXH*b[2]
        H=(nd.binary_fill_holes(S)|nd.binary_closing(S,disco(9)))&~S&(alt<ZC[w]);hl,hn=nd.label(H,np.ones((3,3)));H&=(np.bincount(hl.ravel(),minlength=hn+1)>=6)[hl]|(nd.binary_fill_holes(S)&~S)
        th=np.nan_to_num(Z[...,0]-Z[...,1],nan=9);fino=S&(th<.0050)&~nd.binary_dilation(H,disco(3));SH=nd.binary_closing(S|H,disco(3))|S|H
        M=nd.binary_dilation(H,disco(RAIO_));M=nd.binary_closing(M,disco(3))&SH;M&=~(S&(th>.011));lab,k=nd.label(M);mid=np.nan_to_num(Z.mean(-1));print('asa',w,'pixels de furo',int(H.sum()),'remendos',k)
        for g in range(1,k+1):
            m=lab==g
            if not (m&H).any() or m.sum()<40:continue
            ex=nd.binary_dilation(m,disco(3));fo=nd.binary_dilation(m,disco(14));fo=fo&(fino|m|ex)
            # no dedo da asa o remendo passa por dentro do tubo
            dedo=S&(th>.0062)&(th<8);fo|=nd.binary_dilation(m,disco(14))&dedo;zz=harmonico(fo,(fino|dedo)&fo,mid[...,None])[...,0];fc=fino&fo&~nd.binary_dilation(H,disco(10));cc_=harmonico(fo,fc if fc.sum()>40 else fino&fo,C)
            G=nd.gaussian_filter(m.astype(float),.9)
            # perfil da borda: mergulha na membrana onde encosta nela e fecha em bico onde e a beira da asa
            dm=nd.distance_transform_edt(m);ar_=nd.distance_transform_edt(SH|m);ds=nd.distance_transform_edt(~(SH&~m));beira=np.clip(ds/3,0,1)*(nd.binary_dilation(~(SH|m),disco(5)));t_=np.clip((dm-.5)/3,0,1);t_=t_*t_*(3-2*t_)
            esp=(MEIA+FOLGA*.5)*t_+(1-t_)*((MEIA-FOLGA*1.1)*(1-beira)+.0001*beira);dsu=nd.gaussian_filter(dm,.8)
            # tira o trecho rasgado que ficou por baixo
            I2=nd.binary_erosion(m|~SH,disco(2))&m;pi_=np.round((P[:,:2]-lo)/PXH).astype(int).clip(0,D-1);dent=(l==w)&I2[tuple(pi_.T)]&((abs(P[:,2]-zz[tuple(pi_.T)])<.0045)|((th[tuple(pi_.T)]<.009)&(abs(P[:,2]-zz[tuple(pi_.T)])<.014)));dent&=longe;apaga|=dent[F].all(1)
            FILA.append((w,g,m,ex,G,dsu,esp,zz,nd.gaussian_filter((dedo&m).astype(float),.6),cc_,c,a,b,n,lo,D))
    I=Image.new('L',(N,N));d=ImageDraw.Draw(I)
    for t in U[~apaga]*N:d.polygon([tuple(q) for q in t],fill=255,outline=255)
    OC=nd.binary_dilation(np.array(I)>0,iterations=2);OC[:4]=OC[-4:]=1;OC[:,:4]=OC[:,-4:]=1
    for w,g,m,ex,G,dsu,esp,zz,dg,cc_,c,a,b,n,lo,D in sorted(FILA,key=lambda t:-t[2].sum()):
        for sinal in(1,-1):
            bx=np.argwhere(ex);i0,j0=bx.min(0);i1,j1=bx.max(0)+1;cb=cc_[i0:i1,j0:j1,(0 if sinal>0 else 3):(3 if sinal>0 else 6)];cb=harmonico(np.ones(cb.shape[:2],bool),ex[i0:i1,j0:j1],cb);melhor=None
            for esc in(1.,.8,.65,.5,.4,.3,.22,.16):   # procura lugar livre com o formato do remendo; se nao cabe, diminui a densidade
                W_,H_=[int(np.ceil((t-1)*esc))+1 for t in cb.shape[:2]];gx,gy=np.meshgrid(np.arange(W_)/esc,np.arange(H_)/esc,indexing='ij');ms=nd.map_coordinates(ex[i0:i1,j0:j1].astype(float),[gx,gy],order=1,mode='nearest')>.02
                for giro in range(2):
                    k_=ms.T if not giro else ms;pe=nd.binary_dilation(np.pad(k_,1));r=fftconvolve(OC.astype(float),pe[::-1,::-1].astype(float),mode='valid');q=np.argwhere(r<.5)
                    if len(q):melhor=(giro,q[0][0]+1,q[0][1]+1);break
                if melhor:break
            if melhor is None:raise SystemExit('sem espaco no atlas para o remendo')
            giro,y0,x0=melhor;OC[y0-1:y0-1+pe.shape[0],x0-1:x0-1+pe.shape[1]]|=pe;print('  remendo',g,'lado',sinal,'escala',esc,'px',int(m.sum()))
            cor=np.stack([nd.map_coordinates(cb[...,t],[gx,gy],order=1,mode='nearest') for t in range(3)],-1);cor=cor if giro else cor.transpose(1,0,2)
            yy,xx=np.where(pe);yy=yy-1;xx=xx-1;cy,cx=yy.clip(0,cor.shape[0]-1),xx.clip(0,cor.shape[1]-1);PX['cor'][y0+yy,x0+xx,:3]=cor[cy,cx];PX['nor'][y0+yy,x0+xx,:3]=(.5,.5,1.);PX['mr'][y0+yy,x0+xx,:3]=MRM(PX['mr'],U,F,l,w,N)
            pts=[];ed=[]
            for lp in contornos(np.pad(G,1)[:]):
                lp=lp-1
                if len(lp)<6:continue
                h=len(lp)//2;s=np.r_[rdp(lp[:h+1],.35)[:-1],rdp(np.r_[lp[h:],lp[:1]],.35)[:-1]];k0=len(pts);pts+=s.tolist();ed+=[(k0+i,k0+(i+1)%len(s)) for i in range(len(s))]
            for lp in contornos(np.pad(dsu,1),3.2):
                if len(lp)>8:pts+=(rdp(lp,.35)-1).tolist()
            er=nd.binary_erosion(m,disco(5))
            for i in range(3,D[0],7):
                for j in range(3,D[1],7):
                    if er[i,j]:pts.append([i,j])
            vv,_,ff,*_=delaunay_2d_cdt([Vector(p) for p in pts],ed,[],0,1e-4)
            q=A([x[:] for x in vv]);ff=[t for t in ff if len(t)==3];ce=A([q[list(t)].mean(0) for t in ff]);dn=nd.map_coordinates(G,ce.T,order=1)>.5;ff=[t for t,x in zip(ff,dn) if x]
            z=nd.map_coordinates(zz,q.T,order=1,mode='nearest')+sinal*nd.map_coordinates(esp,q.T,order=1,mode='nearest');X=c+a*(lo[0]+q[:,:1]*PXH)+b*(lo[1]+q[:,1:]*PXH)+n*z[:,None];us=set(i for t in ff for i in t);mp={};k0=sum(len(x) for x in NV)
            for i in sorted(us):mp[i]=k0+len(mp)
            NV.append(X[sorted(us)]);NL_+=[w]*len(us)
            uv=np.c_[x0+.5+(q[:,0]-i0)*esc,y0+.5+(q[:,1]-j0)*esc] if not giro else np.c_[x0+.5+(q[:,1]-j0)*esc,y0+.5+(q[:,0]-i0)*esc]
            for t in ff:
                nr=np.cross(X[t[1]]-X[t[0]],X[t[2]]-X[t[0]])@n;t=t if nr*sinal>0 else t[::-1];NF_.append([mp[i] for i in t]);NU.append(uv[list(t)]/N)
    NV=np.concatenate(NV);print('faces rasgadas tiradas',int(apaga.sum()),'faces novas',len(NF_))
    for k,i in ims.items():i.pixels.foreach_set(PX[k].ravel());i.update();i.pack()
    bm=bmesh.new();bm.from_mesh(me);uvl=bm.loops.layers.uv.active;lay=bm.verts.layers.int.new('rot');bm.faces.ensure_lookup_table()
    for v_ in bm.verts:v_[lay]=int(l[v_.index])
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in np.where(apaga)[0]],context='FACES_ONLY')
    for e in [e for e in bm.edges if not e.link_faces]:bm.edges.remove(e)
    for v_ in [x for x in bm.verts if not x.link_faces]:bm.verts.remove(v_)
    nv=[bm.verts.new(x) for x in NV]
    for x,g in zip(nv,NL_):x[lay]=g
    for t,u in zip(NF_,NU):
        f=bm.faces.new([nv[i] for i in t]);f.smooth=True;f.material_index=0
        for lp,q in zip(f.loops,u):lp[uvl].uv=q
    bm.verts.index_update();r=A([x[lay] for x in bm.verts]);bm.verts.layers.int.remove(lay);bm.to_mesh(me);bm.free();return r
_mr={}
def MRM(px,U,F,l,w,N):
    if w not in _mr:t=U[(l[F]==w).all(1)].mean(1);_mr[w]=np.median(px[(t[:,1]*N).astype(int)%N,(t[:,0]*N).astype(int)%N,:3],0)
    return _mr[w]
