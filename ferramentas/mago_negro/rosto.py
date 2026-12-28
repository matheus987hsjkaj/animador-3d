# pintura limpa do rosto (peca 13) e das mechas (14 e 15). No original a tinta do cabelo escorria para a pele, e a da pele e do chapeu para o cabelo.
# uso no rig.py: pinta(PE) logo depois de importar. O rosto e desenhado de frente (900 px = 1 cm do modelo x10) e projetado na textura.
import bpy,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import distance_transform_edt,gaussian_filter
S,X0,Z0,H,W,CXP=9000,-.030,.745,1260,773,375
def desenho():
    k=3;im=Image.new('RGB',(W*k,H*k),(193,223,235));f=lambda p:[(x*k,y*k) for x,y in p]
    def mancha(pts,cor,b,forca=1.):
        nonlocal im
        m=Image.new('L',im.size,0);d=ImageDraw.Draw(m);[d.polygon(f(p),fill=int(255*forca)) for p in pts];im=Image.composite(Image.new('RGB',im.size,cor),im,m.filter(ImageFilter.GaussianBlur(b*k)))
    es=lambda p:[[(CXP+x,y) for x,y in p],[(CXP-x,y) for x,y in p]]
    def curva(p,n=24):   # passa pelos pontos (catmull-rom)
        p=np.array([p[0],*p,p[-1]],float);o=[]
        for i in range(1,len(p)-2):
            for t in np.linspace(0,1,n,endpoint=i==len(p)-3):o.append(.5*(2*p[i]+(p[i+1]-p[i-1])*t+(2*p[i-1]-5*p[i]+4*p[i+1]-p[i+2])*t*t+(3*p[i]-p[i-1]-3*p[i+1]+p[i+2])*t**3))
        return np.array(o)
    def traco(p,w):   # linha com espessura variavel
        c=curva(p);t=np.gradient(c,axis=0);n=np.stack([-t[:,1],t[:,0]],1);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;e=np.interp(np.linspace(0,1,len(c)),np.linspace(0,1,len(w)),w)[:,None]/2;return [tuple(q) for q in np.r_[c+n*e,(c-n*e)[::-1]]]
    # sombras: aba do chapeu na testa, lado do rosto, orbita, nariz
    mancha([[(-50,380),(823,380),(823,560),(620,585),(375,640),(130,585),(-50,560)]],(136,172,200),26,.95)
    mancha(es([(255,520),(420,520),(420,1000),(190,1000),(232,860)]),(150,186,210),24,.85)
    mancha(es([(35,672),(95,628),(225,596),(245,640),(205,690),(70,712)]),(128,163,196),11,.85)
    mancha([[(372,690),(392,700),(398,800),(414,838),(376,850)]],(122,160,188),5,.95)
    mancha([[(352,838),(375,850),(402,838),(376,860)]],(96,130,160),3,.8)
    # olhos
    olho=np.r_[curva([(56,697),(118,672),(222,634)]),curva([(222,634),(188,684),(122,704),(56,697)])]
    m=Image.new('L',im.size,0);d=ImageDraw.Draw(m);[d.polygon(f(p),fill=255) for p in es(olho)];e=Image.new('RGB',im.size,(238,243,248));g=ImageDraw.Draw(e)
    for q in(1,-1):
        cx,cy=CXP+q*130,680;el=lambda r,s,c,dx=0,dy=0:g.ellipse(f([(cx+dx-r,cy+dy-s),(cx+dx+r,cy+dy+s)])[0]+f([(cx+dx-r,cy+dy-s),(cx+dx+r,cy+dy+s)])[1],fill=c)
        el(32,34,(16,28,76));el(27,29,(36,80,168));el(19,15,(84,148,220),0,12);el(13,16,(12,16,44));el(8,8,(250,252,255),-11,-6);el(4,4,(210,232,255),11,14)
    s=Image.new('L',im.size,0);d=ImageDraw.Draw(s);[d.polygon(f(p),fill=130) for p in es(traco([(50,694),(118,672),(224,636)],[24,28,24]))];e=Image.composite(Image.new('RGB',im.size,(50,72,120)),e,s.filter(ImageFilter.GaussianBlur(4*k)))
    im=Image.composite(e,im,m)
    PR=(24,26,52);d=ImageDraw.Draw(im)
    for p in es(traco([(42,702),(66,692),(118,667),(176,645),(244,610)],[3,13,17,17,2])):d.polygon(f(p),fill=PR)
    for p in es(traco([(60,699),(122,706),(190,686),(224,642)],[2,5,7,4])):d.polygon(f(p),fill=(52,64,104))
    for p in es(traco([(96,652),(150,632),(218,606)],[1,4,1])):d.polygon(f(p),fill=(84,112,152))
    for p in es(traco([(24,676),(54,650),(130,614),(240,560)],[10,21,17,2])):d.polygon(f(p),fill=(52,44,52))   # sobrancelha
    for p in es(traco([(30,671),(56,647),(130,611),(228,564)],[3,8,6,1])):d.polygon(f(p),fill=(150,124,72))
    # boca
    d.polygon(f(traco([(326,900),(350,894),(375,896),(400,894),(424,900)],[2,5,6,5,2])),fill=(74,88,128));mancha([[(350,922),(375,930),(400,922),(375,918)]],(130,164,192),4,.9);mancha([[(345,902),(405,902),(390,914),(360,914)]],(214,226,238),4,.7)
    mancha(es([(75,985),(170,900),(190,930),(90,1040)]),(160,196,216),12,.7)
    im=im.resize((W,H),Image.LANCZOS);return np.asarray(im,np.float32)/255
def _dados(o):
    me=o.data;im=[n.image for n in me.materials[0].node_tree.nodes if n.type=='TEX_IMAGE'][0];return me,im
def _grava(me,a):   # imagem nova: a original esta empacotada e im.copy() voltaria ao que era
    h,w=a.shape[:2];im=bpy.data.images.new(me.name,w,h);im.pixels.foreach_set(a.ravel());im.pack();[n for n in me.materials[0].node_tree.nodes if n.type=='TEX_IMAGE'][0].image=im
def _raster(U,n):
    """texels dentro do triangulo (com 1 de margem) e as coordenadas baricentricas"""
    P=U*n;a,b=np.floor(P.min(0)-1.5).astype(int).clip(0,n-1),np.ceil(P.max(0)+1.5).astype(int).clip(0,n-1);y,x=np.mgrid[a[1]:b[1]+1,a[0]:b[0]+1];d1,d2=P[1]-P[0],P[2]-P[0];D=d1[0]*d2[1]-d1[1]*d2[0]
    if abs(D)<1e-9:return None
    px,py=x+.5-P[0][0],y+.5-P[0][1];u=(px*d2[1]-py*d2[0])/D;v=(d1[0]*py-d1[1]*px)/D;dn=np.minimum(np.minimum(u,v),1-u-v);alt=abs(D)/max(np.linalg.norm(d1),np.linalg.norm(d2),np.linalg.norm(d1-d2));m=dn>-1.3/alt;return y[m],x[m],u[m],v[m],dn[m]*alt
def pinta(PE,N=1024):
    F=desenho();o=PE[13];me,im=_dados(o);im.scale(N,N);a=np.empty(N*N*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(N,N,4);co=np.array([o.matrix_world@v.co for v in me.vertices]);uv=me.uv_layers[0].data;peso=np.full((N,N),-9.)
    for p in me.polygons:
        P=co[list(p.vertices)];U=np.array([uv[l].uv[:] for l in p.loop_indices]);r=_raster(U,N)
        if r is None:continue
        y,x,u,v,dn=r;q=P[0]+u[:,None]*(P[1]-P[0])+v[:,None]*(P[2]-P[0]);n=np.cross(P[1]-P[0],P[2]-P[0]);n/=np.linalg.norm(n)+1e-12
        if q[:,2].max()<.772 or P[:,2].mean()<.777:continue
        c=np.stack([(q[:,0]-X0)*S,H-(q[:,2]-Z0)*S],1);i=np.clip(np.round(c).astype(int),0,[W-1,H-1]);cor=F[i[:,1],i[:,0]] if n[1]<-.02 else np.tile(np.array([150,186,210],np.float32)/255,(len(x),1))
        k=np.clip((.848-q[:,2])/.010,0,1)*(np.clip((.006-q[:,1])/.012,0,1) if n[1]>=-.02 else 1);k=np.where(dn>peso[y,x],k,0);t=dn>peso[y,x];peso[y[t],x[t]]=dn[t]
        a[y,x,:3]=a[y,x,:3]*(1-k[:,None])+cor*k[:,None]
    _grava(me,a)
    for i in(14,15):   # mechas: tudo que nao e loiro vira loiro, puxado do texel loiro mais perto
        me,im=_dados(PE[i]);w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(h,w,4);c=a[...,:3];ok=(c[...,0]-c[...,2]>.20)&(c[...,0]>.55)&(c[...,1]>.50);j=distance_transform_edt(~ok,return_distances=False,return_indices=True);n=c[j[0],j[1]];g=np.stack([gaussian_filter(n[...,q],3) for q in range(3)],-1);m=gaussian_filter((~ok).astype(float),1.2)[...,None].clip(0,1);a[...,:3]=n*(1-m)+g*m;_grava(me,a)
    for i in(4,16,26):   # respingo de cabelo no capuz e na gola
        me,im=_dados(PE[i]);w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(h,w,4);c=a[...,:3];rui=(c[...,0]-c[...,2]>.05)&(c[...,1]-c[...,2]>.03);rui=gaussian_filter(rui.astype(float),2.5)>.12;j=distance_transform_edt(rui,return_distances=False,return_indices=True);n=c[j[0],j[1]];g=np.stack([gaussian_filter(n[...,q],3) for q in range(3)],-1);a[...,:3]=np.where(rui[...,None],g,c);_grava(me,a)
if __name__=='__main__':Image.fromarray((desenho()*255).astype(np.uint8)).save('/tmp/view/desenho.png')
