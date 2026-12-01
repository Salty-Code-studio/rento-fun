import json,math,heapq,os
HERE=os.path.dirname(os.path.abspath(__file__))
L0=12.15; C=math.cos(math.radians(L0))
LON_MIN,LON_MAX,LAT_MIN,LAT_MAX=-68.4225,-68.1925,12.0225,12.3135
W=1000; PAD=30
K=(W-2*PAD)/((LON_MAX-LON_MIN)*C)
H=round(PAD*2+(LAT_MAX-LAT_MIN)*K)
def px(lon,lat): return ((lon-LON_MIN)*C*K+PAD,(LAT_MAX-lat)*K+PAD)
M=111320.0
def mdist(a,b): return math.hypot((a[0]-b[0])*C*M,(a[1]-b[1])*M)
def dp(pts,tol):
    # pts in (lon,lat); tolerance metres
    if len(pts)<3: return pts
    def pd(p,a,b):
        ax,ay=a[0]*C*M,a[1]*M;bx,by=b[0]*C*M,b[1]*M;x,y=p[0]*C*M,p[1]*M
        dx,dy=bx-ax,by-ay;l=dx*dx+dy*dy
        if l==0: return math.hypot(x-ax,y-ay)
        t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/l));return math.hypot(x-ax-t*dx,y-ay-t*dy)
    keep=[False]*len(pts);keep[0]=keep[-1]=True;st=[(0,len(pts)-1)]
    while st:
        i,j=st.pop();md=0;mi=-1
        for k in range(i+1,j):
            d=pd(pts[k],pts[i],pts[j])
            if d>md:md=d;mi=k
        if md>tol: keep[mi]=True;st.append((i,mi));st.append((mi,j))
    return [p for p,k in zip(pts,keep) if k]
def f(v): return ('%.1f'%v).rstrip('0').rstrip('.') if False else '%.1f'%v
def poly_d(pts,tol,closed=True):
    s=dp(pts,tol)
    if closed and s[0]==s[-1]: s=s[:-1]
    xy=[px(*p) for p in s]
    out=[];last=None
    for x,y in xy:
        r=(round(x,1),round(y,1))
        if r!=last: out.append(r);last=r
    d='M'+'L'.join('%s %s'%(f(x),f(y)) for x,y in out)
    return d+('Z' if closed else '')
def area(pts):
    a=0
    for i in range(len(pts)-1):
        a+=pts[i][0]*C*M*pts[i+1][1]*M-pts[i+1][0]*C*M*pts[i][1]*M
    return abs(a)/2
# land
polys=json.load(open(os.path.join(HERE,'polys.json')))
polys=[[tuple(p) for p in q] for q in polys if len(q)>20]
land=[poly_d(q,45) for q in polys]
# water bodies
wd=json.load(open(os.path.join(HERE,'water.json')))
water=[]
for e in wd['elements']:
    if e['type']!='way': continue
    g=[(p['lon'],p['lat']) for p in e['geometry']]
    if g[0]!=g[-1] or len(g)<6: continue
    a=area(g)
    if a>120000 or (e.get('tags',{}).get('landuse')=='salt_pond' and a>40000):
        water.append((a,poly_d(g,40)))
water=[d for a,d in sorted(water,reverse=True)]
# stops
S={
'cruise-pier':('Cruise Pier, Kralendijk',12.1473,-68.2774),
'kralendijk':('Kralendijk',12.1535,-68.2745),
'fort-oranje':('Fort Oranje',12.1489,-68.2765),
'lagun':('Lagun Bay',12.1810,-68.2196),
'lagun-departure':('Lagun ATV Departure',12.1821,-68.2175),
'indian-drawings':('Indian Drawings, Onima',12.2497,-68.3111),
'caves':('Spelonk Caves',12.2187,-68.2171),
'spelonk-lighthouse':('Spelonk Lighthouse',12.2123,-68.1966),
'bolivia-plantation':('Plantage Bolivia',12.2341,-68.2827),
'salt-hills':('Salt Hills',12.0797,-68.2807),
'slave-huts':('White Slave Huts',12.0578,-68.2812),
'willemstoren-lighthouse':('Willemstoren Lighthouse',12.0283,-68.2373),
'pekelmeer':('Pekelmeer Flamingo Sanctuary',12.0483,-68.2541),
'sorobon':('Sorobon Beach',12.0921,-68.2359),
'mangroves':('Lac Bay Mangroves',12.1163,-68.2209),
'seru-largu':('Seru Largu',12.1936,-68.2721),
'rincon':('Rincon',12.2387,-68.3298),
'washington-park-gate':('Washington Park Gate',12.2698,-68.3455),
'boka-slagbaai':('Boka Slagbaai',12.2647,-68.4136),
'te-amo-beach':('Te Amo Beach',12.1346,-68.2798),
}
stops={k:{'name':v[0],'lat':v[1],'lon':v[2]} for k,v in S.items()}
for k,s in stops.items():
    x,y=px(s['lon'],s['lat']);s['x']=round(x,1);s['y']=round(y,1)
# roads graph
rd=json.load(open(os.path.join(HERE,'roads.json')))
def nk(p): return (round(p['lon'],6),round(p['lat'],6))
adj={}
for e in rd['elements']:
    hw=e['tags'].get('highway')
    if e['tags'].get('access') in('private','no') and hw in('service','residential'): continue
    g=e['geometry']
    for a,b in zip(g,g[1:]):
        A,B=nk(a),nk(b)
        if A==B: continue
        d=mdist(A,B)
        # prefer main roads slightly
        w=d*(1.0 if hw in('primary','secondary','tertiary') else 1.15 if hw=='unclassified' else 1.3)
        adj.setdefault(A,[]).append((B,w));adj.setdefault(B,[]).append((A,w))
nodes=list(adj)
def snap(lon,lat):
    p=(lon,lat);return min(nodes,key=lambda n:mdist(n,p))
_pk=snap(stops['pekelmeer']['lon'],stops['pekelmeer']['lat'])
stops['pekelmeer']['lon'],stops['pekelmeer']['lat']=_pk
stops['pekelmeer']['x'],stops['pekelmeer']['y']=[round(v,1) for v in px(*_pk)]
def dijk(s,t):
    dist={s:0};prev={};h=[(0,s)]
    while h:
        d,u=heapq.heappop(h)
        if u==t:break
        if d>dist.get(u,1e18):continue
        for v,w in adj[u]:
            nd=d+w
            if nd<dist.get(v,1e18):dist[v]=nd;prev[v]=u;heapq.heappush(h,(nd,v))
    if t not in dist:return None
    path=[t]
    while path[-1]!=s:path.append(prev[path[-1]])
    return path[::-1]
R={
'atv-east-coast':['cruise-pier','lagun-departure','indian-drawings','caves','spelonk-lighthouse','lagun-departure'],
'utv-four-seater':['cruise-pier','lagun-departure','spelonk-lighthouse','caves','lagun-departure'],
'land-rover-off-road':['cruise-pier','lagun','indian-drawings','spelonk-lighthouse','bolivia-plantation','cruise-pier'],
'party-bus-history-tour':['cruise-pier','salt-hills','slave-huts','willemstoren-lighthouse','pekelmeer','sorobon','cruise-pier'],
'washington-park-day-tour':['cruise-pier','rincon','washington-park-gate','boka-slagbaai','cruise-pier'],
'private-highlights-tour':['cruise-pier','fort-oranje','seru-largu','mangroves','slave-huts','salt-hills','cruise-pier'],
'cruise-day-beach-escape':['cruise-pier','te-amo-beach','cruise-pier'],
}
def cr(pts):
    # catmull-rom to bezier
    if len(pts)<3: return 'M'+'L'.join('%s %s'%(f(x),f(y)) for x,y in pts)
    d='M%s %s'%(f(pts[0][0]),f(pts[0][1]))
    for i in range(len(pts)-1):
        p0=pts[i-1] if i>0 else pts[i];p1=pts[i];p2=pts[i+1];p3=pts[i+2] if i+2<len(pts) else p2
        c1=(p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6);c2=(p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6)
        d+='C%s %s %s %s %s %s'%(f(c1[0]),f(c1[1]),f(c2[0]),f(c2[1]),f(p2[0]),f(p2[1]))
    return d
routes={};info=[]
for slug,ids in R.items():
    full=[]
    for a,b in zip(ids,ids[1:]):
        sa=snap(stops[a]['lon'],stops[a]['lat']);sb=snap(stops[b]['lon'],stops[b]['lat'])
        sd=(mdist(sa,(stops[a]['lon'],stops[a]['lat'])),mdist(sb,(stops[b]['lon'],stops[b]['lat'])))
        p=dijk(sa,sb)
        if p is None: info.append('NOPATH %s %s->%s'%(slug,a,b)); p=[sa,sb]
        info.append('%s %s->%s snap %.0fm/%.0fm len %d'%(slug,a,b,sd[0],sd[1],len(p)))
        seg=[(stops[a]['lon'],stops[a]['lat'])]+p+[(stops[b]['lon'],stops[b]['lat'])]
        full+= seg if not full else seg[1:]
    s=dp(full,55)
    xy=[px(*p) for p in s]
    xy=[(round(x,1),round(y,1)) for x,y in xy]
    routes[slug]={'stops':ids,'d':cr(xy)}
out='window.RF_MAP = '+json.dumps({'viewBox':'0 0 %d %d'%(W,H),'land':land,'water':water,'stops':{k:{'name':v['name'],'x':v['x'],'y':v['y'],'lat':v['lat'],'lon':v['lon']} for k,v in stops.items()},'routes':routes},separators=(',',':'))+';\n'
open(os.path.join(HERE,'..','..','js','map-data.js'),'w').write(out)
print('\n'.join(info));print(len(out),'bytes',len(land),'land',len(water),'water',sum(len(x) for x in land))
