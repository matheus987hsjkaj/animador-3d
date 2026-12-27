
import sys,json,os
M=sys.argv[1];p=f'/root/w/desvio_{M}.json';D=json.load(open(p)) if os.path.exists(p) else {}
for l in sys.stdin:
    if l.startswith('DV '):d=json.loads(l[3:]);print(d['clipe'],d.pop('custo'));D[d.pop('clipe')]=d
    elif 'Error' in l:print(l)
json.dump(D,open(p,'w'))
