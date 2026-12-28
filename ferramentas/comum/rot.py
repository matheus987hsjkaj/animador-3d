# rotacao leve em python puro, com a mesma interface usada do scipy Rotation (bem mais rapida para uma rotacao por vez)
import math,numpy as np
class R:
    __slots__=('q',)
    def __init__(s,x,y,z,w):s.q=(x,y,z,w)
    @staticmethod
    def identity():return R(0.,0.,0.,1.)
    @staticmethod
    def from_quat(q):x,y,z,w=(float(v) for v in q);n=math.sqrt(x*x+y*y+z*z+w*w);return R(x/n,y/n,z/n,w/n)
    @staticmethod
    def from_rotvec(v,degrees=False):
        x,y,z=float(v[0]),float(v[1]),float(v[2])
        if degrees:k=math.pi/180;x*=k;y*=k;z*=k
        a=math.sqrt(x*x+y*y+z*z);k=.5-a*a/48 if a<1e-3 else math.sin(a/2)/a;return R(x*k,y*k,z*k,math.cos(a/2))
    @staticmethod
    def from_euler(s,e,degrees=False):
        r=None;k=math.pi/360 if degrees else .5
        if s!=s.upper():s=s[::-1].upper();e=list(e)[::-1]   # minusculas: eixos fixos
        for c,a in zip(s,e):
            a=float(a)*k;n,w=math.sin(a),math.cos(a);t=R(n if c=='X' else 0.,n if c=='Y' else 0.,n if c=='Z' else 0.,w);r=t if r is None else r*t
        return r
    @staticmethod
    def from_matrix(m):
        from mathutils import Matrix
        w,x,y,z=Matrix([list(map(float,l)) for l in m]).to_quaternion();return R.from_quat((x,y,z,w))
    def __mul__(a,b):
        x,y,z,w=a.q;p,q,r,s=b.q;X=w*p+x*s+y*r-z*q;Y=w*q-x*r+y*s+z*p;Z=w*r+x*q-y*p+z*s;W=w*s-x*p-y*q-z*r;n=1/math.sqrt(X*X+Y*Y+Z*Z+W*W);return R(X*n,Y*n,Z*n,W*n)
    def inv(s):x,y,z,w=s.q;return R(-x,-y,-z,w)
    def as_quat(s):return np.array(s.q)
    def as_matrix(s):x,y,z,w=s.q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    def as_rotvec(s):
        x,y,z,w=s.q
        if w<0:x,y,z,w=-x,-y,-z,-w
        n=math.sqrt(x*x+y*y+z*z);k=2/w if n<1e-9 else 2*math.atan2(n,w)/n;return np.array([x*k,y*k,z*k])
    def magnitude(s):x,y,z,w=s.q;return 2*math.atan2(math.sqrt(x*x+y*y+z*z),abs(w))
    def apply(s,v):
        if getattr(v,'ndim',1)==2 or (not hasattr(v,'ndim') and hasattr(v[0],'__len__')):return np.asarray(v,float)@s.as_matrix().T
        x,y,z,w=s.q;a,b,c=float(v[0]),float(v[1]),float(v[2]);p=2*(y*c-z*b);q=2*(z*a-x*c);r=2*(x*b-y*a);return np.array([a+w*p+y*r-z*q,b+w*q+z*p-x*r,c+w*r+x*q-y*p])
if __name__=='__main__':  # confere com o scipy
    from scipy.spatial.transform import Rotation as S
    g=np.random.default_rng(0);e=0
    for _ in range(400):
        v,u,p=g.normal(size=3)*2,g.normal(size=3)*200,g.normal(size=3);a,b=R.from_rotvec(v),S.from_rotvec(v);c,d=R.from_euler('ZXY',u,True),S.from_euler('ZXY',u,degrees=True)
        e=max(e,*(abs(np.asarray(m)-n).max() for m,n in(((a*c).as_matrix(),(b*d).as_matrix()),((a.inv()*c).as_rotvec(),(b.inv()*d).as_rotvec()),(a.apply(p),b.apply(p)),(c.apply(np.stack([p,v])),d.apply(np.stack([p,v]))),(c.magnitude(),d.magnitude()))))
    print('erro maximo',e)
