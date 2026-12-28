import json,struct,sys
for p in sys.argv[1:]:
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);N=g['nodes'];A=g['accessors']
    print('\n##',p[9:],g['asset'].get('generator'),'ext',g.get('extensionsUsed'))
    print('tris',[(m.get('name'),sum(A[q['indices']]['count']//3 for q in m['primitives']),[list(q['attributes']) for q in m['primitives']][0]) for m in g['meshes']])
    print('mats',[m.get('name') for m in g.get('materials',[])],'skins',[len(s['joints']) for s in g.get('skins',[])])
    print('nodes',[x.get('name') for x in N])
    print('extras',g.get('scenes'),g['asset'].get('extras'))
    for a in g['animations']:
        t=[A[s['input']] for s in a['samplers']]
        print(a['name'],'dur',round(max(x['max'][0] for x in t),3),'keys',max(x['count'] for x in t),'ch',len(a['channels']),{k:sum(c['target']['path']==k for c in a['channels']) for k in('translation','rotation','scale','weights')},{s.get('interpolation') for s in a['samplers']})
