import bpy,sys,numpy as np,json
from mathutils import Matrix as M,Vector
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator as PC
S=sys.argv[1];OUT=sys.argv[2];A=np.array;pi=np.pi
bpy.ops.wm.open_mainfile(filepath=S+'/w/rig.blend');sc=bpy.context.scene;sc.render.fps=30
rg=bpy.data.objects['Rig'];o=bpy.data.objects['BlueEyes'];to=bpy.data.objects['Detalhes']
H={b.name:A(b.head_local) for b in rg.data.bones};TL={b.name:A(b.tail_local) for b in rg.data.bones};PAR={b.name:b.parent.name if b.parent else None for b in rg.data.bones};BO=[b.name for b in rg.data.bones]
HF={'':[A(x) for x in json.load(open(S+'/w/hf.json'))]}
E3=lambda e:R.from_euler('ZXY',[e[2],e[0],e[1]],degrees=True) # inclina, rola, gira
nz=lambda v:A(v,float)/max(np.linalg.norm(v),1e-9);I=R.identity()
def swing(a,b):
    a,b=nz(a),nz(b);c=np.cross(a,b);s=np.linalg.norm(c);d=a@b
    if s<1e-7:return I if d>0 else R.from_rotvec(pi*nz(np.cross(a,[.3,.9,.1])))
    return R.from_rotvec(c/s*np.arctan2(s,d))
def sl(a,b,t):return R.from_rotvec((b*a.inv()).as_rotvec()*t)*a
JW={}
for k,(f,l,u,fj) in HF.items():
    an=np.arccos(f@fj);sg=1 if np.cross(fj,f)@l>0 else -1;JW[k]=(l*sg,an-np.radians(5))
_fr=json.load(open(S+'/w/fr.json'));_c=lambda p:(A(_fr['O'])+A(p)@np.stack([A(_fr[k]) for k in 'flu'])+A([-.035,-.01,0]))*1.04
ARC={'Head':_c((.185,0,.004)),'Jaw':_c((.112,0,-.075))}  # centro das arcadas em repouso (boca toda aberta)
def centro(k,op):  # centro da boca aberta, relativo a dobradica, no repouso da cabeca
    h=H['Jaw'+k];return (ARC['Head']-h+R.from_rotvec(JW[k][0]*JW[k][1]*(1-op)).apply(ARC['Jaw']-h))/2
def bis(k,op):return nz(centro(k,op))
def boca(k,Q,X,op,d):  # d=0 garganta, d=1 centro da boca
    return X['Jaw'+k]+Q['Head'+k].apply(centro(k,op)*d)
BASE=dict(hp=(0,0,0),hr=(0,0,0),sp=(0,0,0),ch=(0,0,0),n=(-3,0,2),h=(-14,-4,20),j=(.42,),am=(0,),wu=(4,),wb=(0,),wf=(4,),wd=(0,),
 aL=(0,0,0),aR=(0,0,0),eL=(0,),eR=(0,),gL=(0,),gR=(0,),fL=(0,0,0),fLr=(0,0),fR=(0,0,0),fRr=(0,0),rz=(0,),tp=(0,),ty=(0,),tt=(0,),wv=(1,),tr=(0,))
TGT=A([0,-2.3,.42])
def curve(keys):
    cur=dict(BASE);T=[];Vv={k:[] for k in BASE}
    for f,d in keys:
        cur=dict(BASE) if d=='idle' else {**cur,**d};T.append(f)
        for k in BASE:Vv[k].append(np.atleast_1d(A(cur[k],float)))
    F={k:PC(T,np.stack(v)) for k,v in Vv.items()};N=T[-1]
    def g(t,lag=0):
        t2=np.clip(t-lag*np.sin(pi*np.clip(t/N,0,1)),0,N);return {k:F[k](t2) for k in F}
    return g
def solve(fn,t,N):
    """fn(t,lag)->parametros ; a=fase ciclica (0 no inicio e no fim)"""
    P=fn(t);Q={};X={};a=2*pi*t/N;cyc=max(1,round(N/60));wv=P['wv'][0]
    s=lambda k,p=0.:np.sin(a*k+p)-np.sin(p)
    X['Root']=A([0,0,P['rz'][0]]);Q['Root']=I
    pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    tr=P['tr'][0]*A([np.sin(t*2.6),np.sin(t*3.4+1),np.sin(t*2.1+2)])
    br=s(cyc)*wv
    Q['Hips']=E3(P['hr']+A([.5*br,0,0]));X['Hips']=X['Root']+H['Hips']-H['Root']+H['Root']*0+P['hp']+A([.004*s(1)*wv,0,-.006*(1-np.cos(a*cyc))*wv])
    X['Root']=X['Root']+H['Root'];X['Hips']=X['Hips']+H['Root']
    Q['Spine']=Q['Hips']*E3(P['sp']+A([-.9*br,0,.5*s(1)*wv]));X['Spine']=pl('Spine','Hips')
    Q['Chest']=Q['Spine']*E3(P['ch']+A([-1.7*br,0,.5*s(1)*wv])+tr);X['Chest']=pl('Chest','Spine')
    k='';ph=0;qh=E3(P['h']+wv*A([2.4*s(cyc,.6),1.2*s(1),3.2*s(1,1)])+tr*1.5);n=P['n']+wv*A([1.8*s(cyc),0,2.0*s(1,.4)])
    op=P['j'][0]+.05*wv*s(cyc);q0=qh;m0=H['Jaw']
    for it in range(4 if P['am'][0]>1e-4 else 1):
        if P['am'][0]>1e-4:qh=sl(q0,swing(bis(k,op),TGT-m0),P['am'][0])
        pv='Chest'
        for i in range(1,5):
            b=f'Neck{i}';X[b]=pl(b,pv);Q[b]=sl(Q['Chest'],qh,(i/5)**1.3)*E3(n*[.5,1,1,.6][i-1]);pv=b
        X['Head']=pl('Head',pv);Q['Head']=qh;X['Jaw']=pl('Jaw','Head');m0=X['Jaw']
    OPN[k]=op;Q['Jaw']=qh*R.from_rotvec(JW[k][0]*JW[k][1]*(1-max(op,0)))
    for sd,q in(('L',1),('R',-1)):
        pv='Chest';wn=[]
        for i in range(1,7):
            b=f'Wing{i}.{sd}';lg=1.5*(i-1);W_=lambda q_:A([fn(q_,lg)[k_][0] for k_ in('wu','wb','wf','wd')])
            v=W_(t)-W_(0)+A([fn(0)[k_][0] for k_ in('wu','wb','wf','wd')]);p=dict(zip(('wu','wb','wf','wd'),v[:,None]))
            # ponta atrasada: dobra contra a velocidade da raiz (na descida fica para cima, na subida pende)
            if getattr(fn,'cic',0):vel=(W_(t+1)-W_(t-1)-W_(1)+W_(-1))[0]/2
            else:vel=(W_(min(t+1,N))-W_(max(t-1,0)))[0]/2*np.clip(min(t,N-t)/4,0,1)
            fol=-9*np.tanh(vel*[0,0,1.0,1.5,1.7,1.6,1.5][i]/9)
            up=(p['wu'][0]+2.6*wv*s(cyc,-.3) if i==1 else p['wb'][0]*(1 if i==2 else .45)+.7*wv*s(cyc,-.45*i)+fol)
            fw=p['wf'][0]*(1. if i>1 else 1.4)+.6*wv*s(cyc,-.5*i);X[b]=pl(b,pv);Q[b]=Q[pv]*E3((p['wd'][0] if i==1 else 0,up*q,-fw*q));pv=b
        sh,ua,fo,ha=[x+'.'+sd for x in('Shoulder','UpperArm','Forearm','Hand')]
        X[sh]=pl(sh,'Chest');Q[sh]=Q['Chest'];X[ua]=pl(ua,sh);Q[ua]=Q[sh]*E3(P['a'+sd]+wv*A([2.2*s(cyc,-.6*q),0,0]));X[fo]=pl(fo,ua);Q[fo]=Q[ua]*E3((P['e'+sd][0]+wv*2*s(cyc,-1.),0,0));X[ha]=pl(ha,fo);Q[ha]=Q[fo]*E3((P['g'+sd][0]*.4+wv*3*s(cyc,-1.6),0,0));fg='Fingers.'+sd;X[fg]=pl(fg,ha);Q[fg]=Q[ha]*E3((P['g'+sd][0]+wv*4*s(cyc,-2.2),0,0))
        th,sn,ft=[x+'.'+sd for x in('Thigh','Shin','Foot')];X[th]=pl(th,'Hips');yaw=E3((0,0,P[f'f{sd}r'][1]));Qf=yaw*E3((P[f'f{sd}r'][0],0,0));an=H[ft]+P['f'+sd]+A([0,0,P['rz'][0]])
        a_,b_=np.linalg.norm(H[sn]-H[th]),np.linalg.norm(H[ft]-H[sn]);d=an-X[th];L=np.linalg.norm(d);L2=np.clip(L,abs(a_-b_)*1.05,(a_+b_)*.995);err[sd]=max(err.get(sd,0),L-L2);u=nz(d)
        r0=H[sn]-H[th];u0=nz(H[ft]-H[th]);pole=(swing(u0,u)*yaw).apply(r0-u0*(r0@u0));pole=nz(pole-u*(pole@u));x=(a_*a_-b_*b_+L2*L2)/(2*L2);kn=X[th]+u*x+pole*np.sqrt(max(a_*a_-x*x,0));an=X[th]+u*L2
        Q[th]=swing(H[sn]-H[th],kn-X[th]);X[sn]=kn;Q[sn]=Q[th]*swing(H[ft]-H[sn],Q[th].inv().apply(an-kn));X[ft]=an;Q[ft]=Qf
    pv='Hips'
    # cauda: onda que corre da base a ponta; base compensa parte do quadril para nao afundar
    for i in range(1,16):
        p=fn(t,min(1.1*i,12));b=f'Tail{i:02d}';w=min(1,i/5)
        e=A([p['tp'][0]*(1.6 if i<4 else .25),0,p['ty'][0]*(.35+.09*i)+p['tt'][0]*max(0,i-7)*.3+wv*1.9*w*s(1,-.42*i)+wv*.8*w*s(cyc,-.6*i)]);X[b]=pl(b,pv)
        if i==1:Q[b]=sl(I,Q['Hips'],.35)*E3(e)
        else:Q[b]=Q[pv]*E3(e)
        pv=b
    return Q,X
err={};OPN={}
D2=lambda **k:k
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/clipes.py').read())
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/fx.py').read())
PAR={b.name:b.parent.name if b.parent else None for b in rg.data.bones}
REST={b.name:b.matrix_local.copy() for b in rg.data.bones};ORD=[b.name for b in rg.data.bones]
def m4(p,q):
    m=np.eye(4);m[:3,:3]=q.as_matrix();m[:3,3]=p;return M(m.tolist())
def fcs(ac):return ac.layers[0].strips[0].channelbags[0].fcurves
rg.animation_data_create()
INV={b:REST[b].inverted() for b in ORD}
LOC={b:(INV[PAR[b]]@REST[b]).inverted() if PAR[b] else INV[b] for b in ORD}
ONLY=sys.argv[3].split(',') if len(sys.argv)>3 else ORDER
for nm in ORDER:
    if nm not in ONLY:continue
    fn,N=CL[nm];ac=bpy.data.actions.new(nm);ac.use_fake_user=True;err.clear();data={b:np.zeros((N+1,10)) for b in ORD};prev={}
    for f in range(N+1):
        Q,X=solve(fn,f,N);pose={b:m4(X[b],Q[b])@REST[b].to_3x3().to_4x4() for b in X};fr=fx(nm,f,N,Q,X);rt=pose['Root'].inverted()
        for b in ORD:
            s=(1,1,1)
            if b in fr:p,q,s=fr[b];s=(s[0],s[2],s[1]);lm=rt@(m4(p,q)@REST[b].to_3x3().to_4x4())
            else:lm=pose[PAR[b]].inverted()@pose[b] if PAR[b] else pose[b]
            l,qq,_=(LOC[b]@lm).decompose()
            if b in prev and prev[b].dot(qq)<0:qq=-qq
            prev[b]=qq.copy();data[b][f]=[*l,*qq,*s]
    sl_=ac.slots.new('OBJECT',nm);st=ac.layers.new('L').strips.new(type='KEYFRAME');cb=st.channelbag(sl_,ensure=True)
    for b in ORD:
        rg.pose.bones[b].rotation_mode='QUATERNION'
        for path,c0,n in(('location',0,3),('rotation_quaternion',3,4),('scale',7,3)):
            for i in range(n):
                y=data[b][:,c0+i];fc=cb.fcurves.new(f'pose.bones["{b}"].{path}',index=i);k=[0] if np.ptp(y)<1e-7 else range(N+1)
                fc.keyframe_points.add(len(k));fc.keyframe_points.foreach_set('co',np.c_[list(k),y[list(k)]].ravel());fc.keyframe_points.foreach_set('interpolation',[1]*len(k));fc.update()
    print(nm,N,'pe fora do alcance',{k:round(float(v),4) for k,v in err.items()})
a0=bpy.data.actions[ONLY[0]];rg.animation_data.action=a0;rg.animation_data.action_slot=a0.slots[0];sc.frame_start=0;sc.frame_end=CL[ONLY[0]][1];sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'.blend',compress=True)
bpy.ops.export_scene.gltf(filepath=OUT+'.glb',export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_yup=True,export_image_format='AUTO',export_def_bones=False,export_optimize_animation_size=True)
