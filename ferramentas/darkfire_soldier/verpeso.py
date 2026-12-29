# pinta cada vertice com a cor do osso dominante misturada pelos pesos -> /tmp/peso.blend
import sys;sys.path.insert(0,'/root/w')
from riglib import *
bpy.ops.wm.open_mainfile(filepath='/root/w/dfs/rig.blend');o=bpy.data.objects['Darkfire_Soldier'];d=np.load('/root/w/dfs/w.npz');W=d['W'];rg=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 4);C=rg.uniform(.05,1,(W.shape[1],3));c=W@C
ca=o.data.color_attributes.new('c','FLOAT_COLOR','POINT');ca.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f4').ravel());o.data.color_attributes.active_color=ca;[bpy.data.objects.remove(k) for k in list(bpy.data.objects) if k is not o];o.modifiers.clear();bpy.ops.wm.save_as_mainfile(filepath='/tmp/peso.blend')
