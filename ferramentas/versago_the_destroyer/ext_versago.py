# a.blend -> d.npz (vertices, arestas, cor por vertice)
import bpy,sys;sys.path.insert(0,'/root/w')
from riglib import *
bpy.ops.wm.open_mainfile(filepath='versago/a.blend');o=bpy.data.objects['Versago_the_Destroyer'];co,E=arr(o)
[setattr(i,'name','BaseColor') for i in bpy.data.images if i.size[0]];col=color(o);F=A([p.vertices[:] for p in o.data.polygons]);np.savez('versago/d.npz',co=co,E=E,col=col,F=F);print(len(co))
