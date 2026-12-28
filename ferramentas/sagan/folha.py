import json,sys
# folha.py saida 'Clipe:0,5,9;...' yaws dist tz ty
o,c,ys,d,tz=sys.argv[1],sys.argv[2],[float(v) for v in sys.argv[3].split(',')],float(sys.argv[4]),float(sys.argv[5]);ty=float(sys.argv[6]) if len(sys.argv)>6 else 0
json.dump([dict(a=k.split(':')[0],f=float(f),y=y,d=d,t=[0,ty,tz],u=.25) for k in c.split(';') for y in ys for f in k.split(':')[1].split(',')],open(o,'w'))
