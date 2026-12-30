"""Overture Maps extracts (b, p, r, w .json) -> scene.json in metres around the Burj Khalifa. Run: python3 prep.py <folder>"""
import json,sys,math
from shapely.geometry import shape,Point,Polygon,MultiPoint,box
from shapely.ops import transform,unary_union
D=sys.argv[1]; L=lambda q:json.load(open(f"{D}/{q}.json"))
f=lambda x,y,z=None:((x-55.2744)*100726,-(y-25.1972)*110800)
O=Point(0,0); R=3600
def rings(g):
    for q in (g.geoms if g.geom_type=="MultiPolygon" else [g]):
        if q.geom_type=="Polygon" and q.area>20:
            q=q.simplify(1.2)
            if q.geom_type=="Polygon" and not q.is_empty: yield [round(c,1) for a in list(q.exterior.coords)[:-1] for c in a]
r=L("r"); rd=[(x["names"] or "",x["class"],transform(f,shape(x["g"]))) for x in r if x["subtype"]=="road"]
hull=unary_union([g for n,c,g in rd if n=="شارع الشيخ محمد بن راشد" and c=="primary" and g.distance(O)<900]).convex_hull.buffer(130)
bb=transform(f,Polygon([(55.2590,25.1880),(55.2640,25.1925),(55.2690,25.1900),(55.2745,25.1872),(55.2790,25.1850),(55.2890,25.1850),(55.2900,25.1760),(55.2780,25.1760),(55.2640,25.1790),(55.2580,25.1840)]))
B=[];burj=[];K="289645fe-e8fe-4e06-bdab-b7c2e8ccb5f6"
for x in L("p"):
    if x["building_id"]==K and (x["height"] or 0)>15:
        for q in rings(transform(f,shape(x["g"]))): burj.append([x["height"],q])
st=None
for i,x in enumerate(L("b")):
    g=transform(f,shape(x["g"])); c=g.centroid; d=c.distance(O)
    if d>R or x["id"]==K: continue
    if x["names"]=="دبي مول / برج خليفة": st=[c.x,c.y]
    a=g.area; h=x["height"] or (x["num_floors"] or 0)*3.7 or (6+(i*7919%7) if a<700 else 14+(i*7919%19))
    big=a>9000 and h<60
    zone=0 if big else 1 if hull.contains(c) else 2 if bb.contains(c) else 0
    for q in rings(g): B.append([round(h,1),zone,q])
line=lambda g:[round(c,1) for a in g.simplify(1).coords for c in a[:2]]
W={"motorway":17,"trunk":13,"primary":12,"secondary":9,"tertiary":7}; roads=[];red={"around":[],"fcs":[],"szr":[],"suk":[]}
clip=box(*[min(f(55.2590,0)[0],f(55.2855,0)[0]),f(0,25.2235)[1],f(55.2855,0)[0],f(0,25.1870)[1]])
for n,c,g in rd:
    if c not in W or g.distance(O)>R: continue
    roads.append([W[c],line(g)]); k=None
    if "زايد" in n and "الشيخ زايد" in n and c=="motorway": g=g.intersection(clip); k="szr"
    elif n=="شارع الصكوك": k="suk"
    elif n=="شارع المركز المالي - المستوى العلوي": k="fcs"
    elif n in("شارع الشيخ محمد بن راشد","شارع برج خليفة","شارع المركز المالي","شارع الأصايل","Al Asayel Street") or (n=="شارع المستقبل" and g.centroid.x>300): k="around"
    if k and k not in("szr","suk") and g.centroid.distance(O)>1500: k=None
    if k and not g.is_empty:
        for q in (g.geoms if hasattr(g,"geoms") else [g]):
            if q.geom_type=="LineString": red[k].append(line(q))
metro=[line(g) for x in r if x["subtype"]=="rail" and x["names"]=="Red Line Metro" for g in [transform(f,shape(x["g"])).intersection(Point(0,0).buffer(R))] if g.geom_type=="LineString"]
water=[q for x in L("w") if x["g"]["type"].endswith("Polygon") and x["class"]!="swimming_pool" for q in rings(transform(f,shape(x["g"])).intersection(Point(0,0).buffer(R+900)))]
json.dump(dict(B=B,burj=burj,roads=roads,red=red,water=water,metro=metro,station=st),open("scene.json","w"),separators=(",",":"))
print(len(B),len(burj),len(roads),{k:len(v) for k,v in red.items()},len(water),st,[sum(b[1]==z for b in B) for z in(1,2)],[round(v) for v in hull.bounds])
print({k:[[round(min(c[i::2]) ) for i in(0,1)]+[round(max(c[i::2])) for i in(0,1)] for c in [sum(v,[])]] for k,v in red.items()})
