# pes no Destroy: altura do ponto mais baixo de cada bota e quanto ela anda por quadro (sem o tranco da carta)
import sys;CLP=sys.argv[1];sys.argv=['x','/tmp/z','x'];import os;os.environ['SEMFX']='1'
exec(open('/root/w/anim_mg.py').read().split("if __name__=='__main__'")[0]);prepara()
ant={}
for f in range(CL[CLP][1]+1):
    Q,X=quadro(CLP,f);l=[f]
    for s in'LR':
        p=X['Foot.'+s]+Q['Foot.'+s].apply(FP[s]);i=p[:,2].argmin();l+=[round(float(p[i,2]-X['Root'][2]),3),round(float(np.linalg.norm((X['Foot.'+s]-ant.get(s,X['Foot.'+s]))[:2])),3)];ant[s]=X['Foot.'+s]
    print(*l)
