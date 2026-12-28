# poses soltas ou quadros de clipe, sem gravar: python pose_jack.py saida.jpg W H cols 'lista' ; item {p:"NOME" ou "CLIPE:q", y,d,t,u}
import sys,os,json;os.environ['SEMFX']='1';ARGV_=sys.argv;sys.argv=['x','/tmp/z'];exec(open('/root/w/anim_jack.py').read().split("if __name__")[0]);sys.argv=ARGV_
OUT_,W_,H_,C_,L_=ARGV_[1],int(ARGV_[2]),int(ARGV_[3]),int(ARGV_[4]),json.loads(ARGV_[5])
sc.render.engine='CYCLES';sc.render.resolution_x=W_;sc.render.resolution_y=H_;sc.cycles.samples=6;sc.cycles.use_denoising=False;sc.cycles.max_bounces=2;sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('T','4'));sc.view_settings.view_transform='Standard';sc.render.use_persistent_data=True
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.75,1);s=bpy.data.objects.new('sol',bpy.data.lights.new('sol','SUN'));s.data.energy=2.5;s.rotation_euler=(.7,.25,.35);sc.collection.objects.link(s)
me=bpy.data.meshes.new('p');me.from_pydata([(-.31,-.45,-.002),(.31,-.45,-.002),(.31,.45,-.002),(-.31,.45,-.002)],[],[(0,1,2,3)]);pp=bpy.data.objects.new('p',me);sc.collection.objects.link(pp)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));cam.data.angle=np.radians(28);sc.collection.objects.link(cam);sc.camera=cam
for b in rg.pose.bones:b.rotation_mode='QUATERNION'
RR_={b.name:b.matrix_local.to_3x3().to_4x4() for b in rg.data.bones};ims=[]
def poe(P,t,N):
    Q,X,S=solve({k:np.atleast_1d(A(v,float)) for k,v in P.items()},t,N)
    for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*S.get(b,I)
    arruma(Q,X)
    for b in rg.data.bones:
        n_=b.name;M_=m4(X[n_],Q[n_])@RR_[n_]
        if b.parent:p=b.parent.name;Mp=m4(X[p],Q[p])@RR_[p];rg.pose.bones[n_].matrix_basis=(b.parent.matrix_local.inverted()@b.matrix_local).inverted()@(Mp.inverted()@M_)
        else:rg.pose.bones[n_].matrix_basis=b.matrix_local.inverted()@M_
from PIL import Image,ImageDraw
for i,q in enumerate(L_):
    err.clear()
    if ':' in q['p']:c,f=q['p'].split(':');fn,N,_=CL[c];poe(fn(float(f)),float(f),N)
    else:poe({**BASE,**globals()[q['p']]},0,1)
    e_=' '.join(f'{k}{v:.2f}' if v<1 else f'{k}{v:.0f}' for k,v in err.items() if v>.004);print(q['p'],e_)
    y=np.radians(q.get('y',30));d=q.get('d',2.6);t=Vector(q.get('t',(0,0,.5)));cam.location=t+Vector((np.sin(y)*d,-np.cos(y)*d,q.get('u',.35)));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{OUT_}.{i}.png';bpy.ops.render.render(write_still=True)
    im=Image.open(f'{OUT_}.{i}.png').convert('RGB');os.remove(f'{OUT_}.{i}.png');ImageDraw.Draw(im).text((4,3),q['p']+f" y{q.get('y',30)}",fill='yellow');ims.append(im)
S_=Image.new('RGB',(W_*min(C_,len(ims)),H_*-(-len(ims)//C_)))
for i,m in enumerate(ims):S_.paste(m,(i%C_*W_,i//C_*H_))
S_.save(OUT_,quality=88)
