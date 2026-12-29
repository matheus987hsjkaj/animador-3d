# deixa o .glb menor sem mudar o que se ve: as curvas liga/desliga dos quadros de fogo ficam so com as chaves em que algo muda, os ossos deles perdem os canais parados, e dados repetidos viram um so
import json,struct,hashlib,numpy as np
def poda(g,B):
    ac,bv=g['accessors'],g['bufferViews'];ext=bytearray(B);N=g['nodes']
    def le(i):a=ac[i];v=bv[a['bufferView']];k={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(B,'f4',a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    def poe(x,tp):
        while len(ext)%4:ext.append(0)
        d=x.astype('f4').tobytes();bv.append({'buffer':0,'byteOffset':len(ext),'byteLength':len(d)});ext.extend(d);a={'bufferView':len(bv)-1,'componentType':5126,'count':len(x),'type':tp};a['min'],a['max']=x.min(0).tolist(),x.max(0).tolist();ac.append(a);return len(ac)-1
    par={}
    for an in g['animations']:
        for c in an['channels']:
            nd=c['target']['node'];p=c['target']['path']
            if N[nd]['name'].startswith('fx_vivo') and p!='scale':par.setdefault((nd,p),[]).append(le(an['samplers'][c['sampler']]['output']))
    fixo={}
    for k,l in par.items():
        x=np.concatenate(l);assert np.ptp(x,axis=0).max()<5e-3,(N[k[0]]['name'],k[1],np.ptp(x,axis=0));fixo[k]=np.median(x,0)
    for (nd,p),x in fixo.items():N[nd][p]=[float(v) for v in (x/np.linalg.norm(x) if p=='rotation' else x)]
    for an in g['animations']:
        S=an['samplers'];ch=[];ns=[]
        for c in an['channels']:
            nd=c['target']['node'];s=dict(S[c['sampler']])
            if (nd,c['target']['path']) in fixo:continue
            if N[nd]['name'].startswith('fx_vivo'):
                x,y=le(s['input'])[:,0],np.round(le(s['output']),5);m=np.ones(len(x),bool)
                m[1:-1]=(abs(y[1:-1]-y[:-2]).max(1)>0)|(abs(y[1:-1]-y[2:]).max(1)>0);s['input']=poe(x[m][:,None],'SCALAR');s['output']=poe(y[m],'VEC3')
            ns.append(s);ch.append({**c,'sampler':len(ns)-1})
        an['samplers'],an['channels']=ns,ch
    usa=set()   # so o que ainda e usado
    for an in g['animations']:
        for s in an['samplers']:usa|={s['input'],s['output']}
    for m in g['meshes']:
        for p in m['primitives']:usa|=set(p['attributes'].values())|({p['indices']} if 'indices' in p else set())
    usa|={s['inverseBindMatrices'] for s in g['skins']};mp={a:i for i,a in enumerate(sorted(usa))};g['accessors']=[ac[a] for a in sorted(usa)]
    for an in g['animations']:
        for s in an['samplers']:s['input']=mp[s['input']];s['output']=mp[s['output']]
    for m in g['meshes']:
        for p in m['primitives']:
            p['attributes']={k:mp[v] for k,v in p['attributes'].items()}
            if 'indices' in p:p['indices']=mp[p['indices']]
    for s in g['skins']:s['inverseBindMatrices']=mp[s['inverseBindMatrices']]
    ub={a['bufferView'] for a in g['accessors'] if 'bufferView' in a}|{i['bufferView'] for i in g.get('images',[])};mb={v:i for i,v in enumerate(sorted(ub))};g['bufferViews']=[bv[v] for v in sorted(ub)]
    for a in g['accessors']+g.get('images',[]):
        if 'bufferView' in a:a['bufferView']=mb[a['bufferView']]
    return bytes(ext)
def enxuga(arq):
    b=open(arq,'rb').read();n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);B=poda(g,b[28+n:]);bv=g['bufferViews'];ac=g['accessors'];V={};novo=[];mp={}
    out=bytearray()
    for i,v in enumerate(bv):
        o=v.get('byteOffset',0);d=B[o:o+v['byteLength']];k=(hashlib.sha256(d).digest(),v.get('byteStride'),v.get('target'))
        if k not in V:
            while len(out)%4:out.append(0)
            V[k]=len(novo);novo.append({**v,'byteOffset':len(out)});out+=d
        mp[i]=V[k]
    for a in ac:
        if 'bufferView' in a:a['bufferView']=mp[a['bufferView']]
    for im in g.get('images',[]):
        if 'bufferView' in im:im['bufferView']=mp[im['bufferView']]
    K={};na=[];ma={}
    for i,a in enumerate(ac):
        k=json.dumps(a,sort_keys=True)
        if k not in K:K[k]=len(na);na.append(a)
        ma[i]=K[k]
    for an in g['animations']:
        for s in an['samplers']:s['input']=ma[s['input']];s['output']=ma[s['output']]
    for m in g['meshes']:
        for p in m['primitives']:
            p['attributes']={k:ma[x] for k,x in p['attributes'].items()}
            if 'indices' in p:p['indices']=ma[p['indices']]
    for m in g['materials']:   # fogo: so a luz propria aparece, igual em qualquer iluminacao
        if m['name'].startswith('fx_') and 'baseColorTexture' in m.get('pbrMetallicRoughness',{}) and m['name']!='fx_fumaca':m['pbrMetallicRoughness']['baseColorFactor']=[0,0,0,1]
    for s in g['skins']:s['inverseBindMatrices']=ma[s['inverseBindMatrices']]
    while len(out)%4:out.append(0)
    g['bufferViews']=novo;g['accessors']=na;g['buffers']=[{'byteLength':len(out)}];j=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*(-len(j)%4)
    open(arq,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(out))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(out),0x004E4942)+bytes(out));print('enxuga: de',round(len(b)/1e6,2),'para',round((28+len(j)+len(out))/1e6,2),'MB')
