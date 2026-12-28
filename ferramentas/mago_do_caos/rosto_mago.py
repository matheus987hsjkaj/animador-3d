# pintura nova do rosto, seguindo a carta: pele azul, olheira preta, olho creme com iris vermelha, boca no lugar dos labios esculpidos e a marca do queixo.
# O rosto ganha textura propria (1024) em projecao cilindrica: u = angulo em volta do eixo da cabeca, v = altura.
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
A=np.array;N=1024;CX,CY=.005,.0;Z0,Z1=.765,.86;TH=100.
def proj(p):r=np.degrees(np.arctan2(p[...,0]-CX,-(p[...,1]-CY)));return np.stack([(r/TH+1)/2,(p[...,2]-Z0)/(Z1-Z0)],-1)
def desenrola(tris,uvs,px):
    """textura original vista no cilindro: tris (n,3,3), uvs (n,3,2), px (h,w,3)"""
    h,w=px.shape[:2];C=np.zeros((N,N,3));D=np.full((N,N),-9.)
    for P,U in zip(tris,uvs):
        q=proj(P)*N;mn=np.floor(q.min(0)).astype(int);mx=np.ceil(q.max(0)).astype(int)
        if mx[0]-mn[0]>N*.3:continue
        xs,ys=np.meshgrid(np.arange(max(mn[0],0),min(mx[0]+1,N)),np.arange(max(mn[1],0),min(mx[1]+1,N)));T=A([q[0]-q[2],q[1]-q[2]]).T
        if abs(np.linalg.det(T))<1e-9 or not xs.size:continue
        ab=np.linalg.solve(T,np.stack([xs.ravel()+.5-q[2][0],ys.ravel()+.5-q[2][1]]));b=np.stack([ab[0],ab[1],1-ab.sum(0)]);ok=(b>-.02).all(0);b=b[:,ok];x,y=xs.ravel()[ok],ys.ravel()[ok]
        po=b.T@P;r=np.hypot(po[:,0]-CX,po[:,1]-CY);g=r>D[y,x];x,y=x[g],y[g];u=b[:,g].T@U;D[y,x]=r[g];C[y,x]=px[(u[:,1]*h).astype(int)%h,(u[:,0]*w).astype(int)%w]
    return C,D>0
def curva(pts,k=14):  # Catmull-Rom
    p=A([pts[0]]+list(pts)+[pts[-1]],float);o=[]
    for i in range(1,len(p)-2):
        for t in np.linspace(0,1,k,endpoint=False):a,b,c,d=p[i-1:i+3];o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return [tuple(v) for v in o]+[tuple(p[-2])]
def pinta(C):
    """C: fundo original (linha 0 embaixo). As medidas abaixo estao em 700 x 700, com y para baixo e o meio do rosto em x=355"""
    S=2;M=N*S;e=M/700;mid=355
    im=Image.fromarray((np.clip(C[::-1],0,1)*255).astype(np.uint8)).resize((M,M),3)
    def mask(pol,bl=0,esp=True):
        m=Image.new('L',(M,M),0);d=ImageDraw.Draw(m)
        for s in((1,-1) if esp else (1,)):d.polygon([((mid+s*(x-mid))*e,y*e) for x,y in pol],fill=255)
        return m.filter(ImageFilter.GaussianBlur(bl*e)) if bl else m
    def traco(pol,w,bl=0,esp=True):
        m=Image.new('L',(M,M),0);d=ImageDraw.Draw(m)
        for s in((1,-1) if esp else (1,)):
            q=[((mid+s*(x-mid))*e,y*e) for x,y in pol];d.line(q,fill=255,width=max(1,round(w*e)),joint='curve')
            for x,y in(q[0],q[-1]):r=w*e/2;d.ellipse((x-r,y-r,x+r,y+r),fill=255)
        return m.filter(ImageFilter.GaussianBlur(bl*e)) if bl else m
    def cor(m,c,op=1.):im.paste(Image.new('RGB',(M,M),c),(0,0),m.point(lambda v:int(v*op)) if op<1 else m)
    e_=lambda a,b:Image.fromarray((A(a,float)*A(b,float)/255).astype(np.uint8))
    PRETO,FUNDO=(9,10,18),(17,19,32)
    cor(mask([(355,218),(205,232),(168,240),(168,420),(200,520),(262,606),(312,646),(355,656)],3),FUNDO)
    borda=curva([(207,300),(212,345),(221,410),(240,482),(272,550),(310,603),(338,628),(355,633)]);rosto=[(355,300)]+[(207,300)]+borda[1:]
    pele=mask(rosto,1.0);cor(pele,(66,172,214))
    # volume: borda e lateral mais escuras, centro das bochechas mais claro
    cor(e_(pele,traco(borda,34,11)),(24,84,142),.85);cor(e_(pele,mask(curva([(296,400),(318,392),(330,430),(322,480),(300,492),(284,450)]),9)),(120,212,238),.75)
    cor(e_(pele,mask([(355,560),(330,566),(322,596),(340,618),(355,620)],8)),(104,202,232),.6)
    # olheira preta que desce pela bochecha, com pontas
    cor(e_(pele,mask([(355,290),(200,290)]+curva([(208,330),(216,372),(228,420),(243,462),(258,496)])+curva([(258,496),(258,455),(262,418),(274,386),(290,362)])+[(299,392),(307,360),(316,374),(322,346),(334,352),(340,332),(355,326)],.7)),PRETO)
    cor(traco(curva([(222,392),(236,452),(262,512)]),3.2,1.0),(112,206,236),.85)
    # nariz: lateral em sombra, ponte clara, narinas
    cor(mask(curva([(340,338),(337,400),(330,446),(333,468),(345,474)])+[(347,440),(347,338)],2.2),(30,98,158),.80);cor(traco([(355,350),(355,452)],7,2.4,False),(150,226,244),.85)
    cor(mask([(334,468),(355,482),(355,474),(344,467)],1.2),(8,30,62),.95)
    # boca nos labios esculpidos
    cor(mask(curva([(316,529),(336,515),(349,512),(355,516)])+[(355,530)],1.6),(34,112,166),.9);cor(mask(curva([(318,531),(334,548),(355,554)])+[(355,530)],2),(88,190,224),.9)
    cor(traco(curva([(313,526),(333,531),(355,529)]),4.6,.6),(6,20,44));cor(traco(curva([(336,561),(355,564)]),4,2),(24,84,142),.8)
    # marca do queixo
    cor(mask([(355,570),(338,572),(346,583),(346,590),(337,597),(355,622)],.7),PRETO)
    # olhos
    olho=curva([(203,259),(232,275),(268,291),(304,308)])+curva([(304,308),(284,322),(256,328),(230,316),(212,290),(203,259)]);mo=mask(olho,.6)
    cor(mask(curva([(194,246),(236,262),(278,282),(314,308)])+curva([(314,308),(290,334),(252,340),(222,326),(203,292),(194,246)]),1.),PRETO);cor(mo,(250,232,178))
    cor(e_(mo,traco(curva([(203,259),(232,275),(268,291),(304,308)]),10,3)),(150,104,70),.8)
    def disco(x,y,r):m=Image.new('L',(M,M),0);d=ImageDraw.Draw(m);[d.ellipse(((mid+s*(x-mid)-r)*e,(y-r)*e,(mid+s*(x-mid)+r)*e,(y+r)*e),fill=255) for s in(1,-1)];return m.filter(ImageFilter.GaussianBlur(.5*e))
    cor(e_(mo,disco(264,300,19)),(70,8,14));cor(e_(mo,disco(264,301,15)),(176,30,34));cor(e_(mo,disco(264,300,7)),(14,4,8));m=Image.new('L',(M,M),0);d=ImageDraw.Draw(m)
    for s in(1,-1):x=mid+s*(264-mid)-5;d.ellipse(((x-3.4)*e,(302-3.4)*e,(x+3.4)*e,(302+3.4)*e),fill=255)
    cor(e_(mo,m),(255,246,232));cor(traco(curva([(196,248),(234,267),(274,285),(312,309)]),7,.7),PRETO)
    # brilho da palpebra, como na carta
    cor(traco(curva([(246,232),(256,246),(262,262)]),4.5,1.6),(112,128,160),.8);cor(traco(curva([(230,232),(238,244)]),3.5,1.6),(92,106,140),.7)
    return np.asarray(im.resize((N,N),1),np.float32)[::-1]/255
