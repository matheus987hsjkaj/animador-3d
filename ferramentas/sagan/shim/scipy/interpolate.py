# PCHIP em numpy (o Python do Blender nao traz scipy); mesma formula do scipy (Fritsch-Butland)
import numpy as np
class PchipInterpolator:
    def __init__(s,x,y):
        x=np.asarray(x,float);y=np.asarray(y,float);s.x,s.y=x,y;h=np.diff(x);r=(slice(None),)+(None,)*(y.ndim-1);m=np.diff(y,axis=0)/h[r];d=np.zeros_like(y)
        if len(x)==2:d[:]=m[0]
        else:
            w1=(2*h[1:]+h[:-1])[r];w2=(h[1:]+2*h[:-1])[r];a,b=m[:-1],m[1:];ok=(np.sign(a)*np.sign(b))>0
            with np.errstate(all='ignore'):q=(w1+w2)/(w1/a+w2/b)
            d[1:-1]=np.where(ok,q,0)
            for i,h0,h1,m0,m1 in((0,h[0],h[1],m[0],m[1]),(-1,h[-1],h[-2],m[-1],m[-2])):
                e=((2*h0+h1)*m0-h0*m1)/(h0+h1);e=np.where(np.sign(e)!=np.sign(m0),0,e);e=np.where((np.sign(m0)!=np.sign(m1))&(abs(e)>3*abs(m0)),3*m0,e);d[i]=e
        s.d=d
    def __call__(s,t):
        t=float(t);i=int(np.clip(np.searchsorted(s.x,t,side='right')-1,0,len(s.x)-2));h=s.x[i+1]-s.x[i];u=(t-s.x[i])/h
        return s.y[i]*(1+2*u)*(1-u)**2+s.d[i]*h*u*(1-u)**2+s.y[i+1]*u*u*(3-2*u)+s.d[i+1]*h*u*u*(u-1)
