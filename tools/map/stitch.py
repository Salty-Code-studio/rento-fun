import json,math
d=json.load(open('coast.json'))
ways=[[(p['lon'],p['lat']) for p in e['geometry']] for e in d['elements']]
closed=[w for w in ways if w[0]==w[-1]]
open_=[w for w in ways if w[0]!=w[-1]]
def key(p): return (round(p[0],7),round(p[1],7))
polys=closed[:]
while open_:
    cur=open_.pop(0)
    while key(cur[0])!=key(cur[-1]):
        found=False
        for i,w in enumerate(open_):
            if key(w[0])==key(cur[-1]): cur+=w[1:];open_.pop(i);found=True;break
            if key(w[-1])==key(cur[-1]): cur+=w[::-1][1:];open_.pop(i);found=True;break
            if key(w[-1])==key(cur[0]): cur=w[:-1]+cur;open_.pop(i);found=True;break
            if key(w[0])==key(cur[0]): cur=w[::-1][:-1]+cur;open_.pop(i);found=True;break
        if not found: break
    polys.append(cur)
for p in polys:
    lo=[x for x,y in p];la=[y for x,y in p]
    print(len(p),key(p[0])==key(p[-1]),round(min(la),3),round(max(la),3),round(min(lo),3),round(max(lo),3))
json.dump(polys,open('polys.json','w'))
