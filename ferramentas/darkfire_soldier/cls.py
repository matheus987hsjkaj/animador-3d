import sys;sys.path.insert(0,'/root/w')
from riglib import *
import colorsys
def abre_(f):
    bpy.ops.wm.open_mainfile(filepath=f);o=bpy.data.objects['Darkfire_Soldier'];co,E=arr(o);col=color(o)
    mx=col.max(1);mn=col.min(1);d=np.maximum(mx-mn,1e-6);r,g,b=col.T
    h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60;s=d/np.maximum(mx,1e-6)
    return o,co,E,col,h,s,mx
