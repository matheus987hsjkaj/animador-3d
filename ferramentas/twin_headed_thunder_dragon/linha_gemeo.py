# linha central do tronco e da cauda do Twin-Headed Thunder Dragon (cena: x lado, -y frente, z altura), do quadril a ponta
import numpy as np
PT=np.array([(-.115,.030,.455),(-.112,.100,.455),(-.100,.180,.450),(-.078,.260,.440),(-.030,.325,.432),(.027,.385,.420),(.085,.425,.398),(.146,.437,.358),(.200,.436,.315),(.260,.432,.275),(.335,.434,.246),(.400,.456,.250),(.435,.478,.300),(.441,.486,.355),(.425,.483,.400),(.352,.461,.492)])
NT=len(PT)-1
def curva_s(co):
    """posicao ao longo da linha (0 quadril, NT ponta) e distancia"""
    D=[];S=[]
    for i in range(NT):
        a,b=PT[i],PT[i+1];d=b-a;t=((co-a)@d)/(d@d);t=np.clip(t,-3 if i==0 else 0,1);D.append(np.linalg.norm(co-a-t[:,None]*d,axis=1));S.append(i+t)
    D=np.stack(D,1);S=np.stack(S,1);j=D.argmin(1);k=np.arange(len(co));return S[k,j],D[k,j]
