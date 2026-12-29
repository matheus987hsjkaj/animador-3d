# poses soltas ou quadros de clipe, sem gravar: python pose.py saida.jpg W H cols 'lista' ; item [nome ou CLIPE:q, yaw, dist, tx,ty,tz, u]
import sys,os,json
os.environ['SEMFX']='1';AV=sys.argv;sys.argv=['x','/tmp/z'];exec(open('/root/w/s/anim_dfs.py').read().split("if __name__")[0]);sys.argv=AV
OUT_,W_,H_,C_,L_=AV[1],int(AV[2]),int(AV[3]),int(AV[4]),json.loads(AV[5])
sc.render.engine='BLENDER_WORKBENCH';sh=sc.display.shading;sh.light='STUDIO';sh.color_type='TEXTURE';sh.show_shadows=False;sh.show_cavity=True;sc.display.render_aa='8';sc.render.resolution_x=W_;sc.render.resolution_y=H_;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.color=(.30,.34,.40)
me=bpy.data.meshes.new('p');me.from_pydata([(-.31,-.45,-.002),(.31,-.45,-.002),(.31,.45,-.002),(-.31,.45,-.002)],[],[(0,1,2,3)]);pp=bpy.data.objects.new('p',me);sc.collection.objects.link(pp)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));cam.data.angle=np.radians(28);cam.data.clip_start=.01;cam.data.sensor_fit='VERTICAL';sc.collection.objects.link(cam);sc.camera=cam
for b in rg.pose.bones:b.rotation_mode='QUATERNION'
RR_={b.name:b.matrix_local.to_3x3().to_4x4() for b in rg.data.bones};ims=[]
CNT=os.environ.get('COL')
def poe_(P,t,N):
    Q,X,S=solve({k:np.atleast_1d(A(v,float)) for k,v in P.items()},t,N)
    for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*S.get(b,I)
    arruma(Q,X);global AT;AT=(Q['Sword'].apply(D0).round(2).tolist(),Q['Sword'].apply(N0).round(2).tolist(),'pontaz',float((X['Sword']+Q['Sword'].apply(SWP-H['Sword']))[:,2].min().round(3)))
    for b in rg.data.bones:
        n_=b.name;M_=m4(X[n_],Q[n_])@RR_[n_]
        if b.parent:p=b.parent.name;Mp=m4(X[p],Q[p])@RR_[p];rg.pose.bones[n_].matrix_basis=(b.parent.matrix_local.inverted()@b.matrix_local).inverted()@(Mp.inverted()@M_)
        else:rg.pose.bones[n_].matrix_basis=b.matrix_local.inverted()@M_
from PIL import Image,ImageDraw
for i,q in enumerate(L_):
    err.clear();q=q+[30,2.6,0,0,.47,.35][len(q)-1:]
    if ':' in q[0]:c,f=q[0].split(':');fn,N,_=CL[c];poe_(fn(float(f)),float(f),N)
    else:poe_({**BASE,**globals()[q[0]]} if q[0]!='REST' else {**{k:A(v)*0 if k not in('wL','wR','eL','eR','sd','se','hd') else v for k,v in BASE.items()},'wL':H['Hand.L'],'wR':H['Hand.R'],'sd':D0,'se':N0,'hd':(0,0,0)},0,1)
    print('POSE',q[0],' '.join(f'{k}{v:.2f}' if v<1 else f'{k}{v:.0f}' for k,v in err.items() if v>.004),AT)
    y=np.radians(q[1]);d=q[2];t=Vector(q[3:6]);cam.location=t+Vector((np.sin(y)*d,-np.cos(y)*d,q[6]));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{OUT_}.{i}.png';bpy.ops.render.render(write_still=True)
    im=Image.open(f'{OUT_}.{i}.png').convert('RGB');os.remove(f'{OUT_}.{i}.png');ImageDraw.Draw(im).text((4,3),f'{q[0]} y{q[1]}',fill='yellow');ims.append(im)
S_=Image.new('RGB',(W_*min(C_,len(ims)),H_*-(-len(ims)//C_)))
for i,m in enumerate(ims):S_.paste(m,(i%C_*W_,i//C_*H_))
S_.save(OUT_,quality=90)
