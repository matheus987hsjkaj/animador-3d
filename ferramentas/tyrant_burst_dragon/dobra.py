# mede as dobras de cotovelo, joelho, pulso e pescoco em todos os clipes: python dobra.py arquivo.blend -> angulo minimo/maximo e desvio lateral em relacao a pose do modelo
import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);sc=bpy.context.scene;rg=bpy.data.objects['Tyrant_Burst_Dragon_Rig'];B=rg.data.bones;nz=lambda v:v/np.linalg.norm(v)
J=[(a+'.'+s,b+'.'+s,c+'.'+s) for s in 'LR' for a,b,c in(('UpperArm','Forearm','Hand'),('Forearm','Hand','Fingers'),('Thigh','Shin','Foot'),('Wing1','Wing2','Wing3'))]
def ang(P):
    r=[]
    for a,b,c in J:
        A,B_,C=P(a),P(b),P(c);u,v=nz(A-B_),nz(C-B_);r.append((np.degrees(np.arccos(np.clip(u@v,-1,1))),np.cross(u,v)))
    return r
r0=ang(lambda n:np.array(B[n].head_local))
for ac in bpy.data.actions:
    rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0];N=int(ac.frame_range[1]);G=[];L=[]
    for f in range(N+1):
        sc.frame_set(f);P=lambda n:np.array(rg.pose.bones[n].matrix.translation);q=ang(P);G.append([x[0] for x in q])
        # desvio lateral: quanto o plano da dobra gira em volta do osso de cima, em relacao ao modelo
        l=[]
        for (a,b,c),(g0,n0),(g,n) in zip(J,r0,q):
            M=np.array(rg.pose.bones[a].matrix.to_3x3())@np.array(B[a].matrix_local.to_3x3()).T;l.append(np.degrees(np.arccos(np.clip(nz(M@n0)@nz(n),-1,1))))
        L.append(l)
    G=np.array(G);L=np.array(L);print('DOBRA',ac.name,' ; '.join(f"{b} {r0[i][0]:.0f}:{G[:,i].min():.0f}-{G[:,i].max():.0f} lado {L[:,i].max():.0f}" for i,(a,b,c) in enumerate(J)))
