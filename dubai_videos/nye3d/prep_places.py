"""Overture extracts per place -> p_<place>.json, in metres around the fireworks. Run: python3 prep_places.py <folder>"""
import json,sys,math
from shapely.geometry import shape,Point
from shapely.ops import transform
O={"baa":(55.1853,25.1413),"palm":(55.1171,25.1305),"gv":(55.3062,25.0720),"yas":(54.6030,24.4610),"saad":(54.4335,24.5465),"rak":(55.7400,25.6790)}
W={"motorway":17,"trunk":13,"primary":12,"secondary":9,"tertiary":7,"residential":5}
SKIP={"aac5be58","10190829","25318628"}; RED={"a1630a0d"}; WARM={"f5dd550a","48d8a053","d0f03cfd","fe76e4de","88c28445","66448db2","80e3c282"}
for n,(lo,la) in O.items():
    L=lambda q:json.load(open(f"{sys.argv[1]}/{n}/{q}.json")); kx=111320*math.cos(math.radians(la)); f=lambda x,y,z=None:((x-lo)*kx,-(y-la)*110800)
    R=5200 if n in("saad","yas") else 3600; O0=Point(0,0); B=[]; at={}
    co=lambda r:[round(c,1) for a in list(r.coords)[:-1] for c in a]
    for i,x in enumerate(L("b")):
        g=transform(f,shape(x["g"])); c=g.centroid; k=x["id"][:8]; at[k]=[round(c.x),round(c.y)]
        if c.distance(O0)>R or g.area<20 or k in SKIP: continue
        a=g.area; h=x["height"] or (x["num_floors"] or 0)*3.7 or (6+(i*7919%7) if a<700 else 14+(i*7919%19)); z=4 if k in RED else 6 if k in WARM else 0
        for q in (g.geoms if g.geom_type=="MultiPolygon" else [g]):
            q=q.simplify(1.2)
            if q.geom_type!="Polygon" or q.is_empty: continue
            if k=="f5dd550a":  # Atlantis: stepped wings with the arch in the middle
                m=q.minimum_rotated_rectangle.exterior.coords; e=max(((m[j],m[j+1]) for j in range(4)),key=lambda e:math.dist(*e)); l=math.dist(*e); ux,uy=(e[1][0]-e[0][0])/l,(e[1][1]-e[0][1])/l
                pr=lambda s:sum(p*q_ for p,q_ in zip((s[0]-c.x,s[1]-c.y),(ux,uy)))
                band=lambda s0,s1:q.intersection(__import__("shapely.geometry",fromlist=["Polygon"]).Polygon([(c.x+ux*s-uy*w,c.y+uy*s+ux*w) for s,w in((s0,-300),(s1,-300),(s1,300),(s0,300))]))
                for s0,s1,y0,y1 in((-300,-85,0,52),(-85,-58,0,68),(-58,-14,0,95),(-14,14,58,82),(14,58,0,95),(58,85,0,68),(85,300,0,52)):
                    for p in (lambda b:b.geoms if hasattr(b,"geoms") else [b])(band(s0,s1)):
                        if p.geom_type=="Polygon" and p.area>5: B.append([y1,6,co(p.exterior),y0])
                continue
            B.append([round(h,1),z,co(q.exterior)])
    if n=="gv":
        for i in range(34):
            t=i/34*6.283; r=230+70*(i%2); x,y=math.cos(t)*r*1.25,math.sin(t)*r; w,d=34,17; c_,s_=math.cos(t+1.57),math.sin(t+1.57)
            B.append([14+i*7%13,7,[round(v,1) for a,b in((-w,-d),(w,-d),(w,d),(-w,d)) for v in(x+a*c_-b*s_,y+a*s_+b*c_)]])
    roads=[[W[x["class"]],[round(c,1) for a in g.simplify(1).coords for c in a[:2]]] for x in L("r") if x["class"] in W for g in [transform(f,shape(x["g"]))] if g.distance(O0)<R]
    water=[]
    for x in L("w"):
        if not x["g"]["type"].endswith("Polygon"): continue
        g=transform(f,shape(x["g"])).buffer(0).intersection(O0.buffer(9000)).simplify(3)
        for q in (g.geoms if hasattr(g,"geoms") else [g]):
            if q.geom_type=="Polygon" and q.area>150: water.append([co(q.exterior),[co(h) for h in q.interiors if h.length>40]])
    lm={"baa":[["sail",-55,-42,42,-17,-4,46]],"gv":[["wheel",120,60]],"saad":[["dome",*at.get("10190829",[0,0])],["fins",*at.get("25318628",[0,0])]]}.get(n,[])
    json.dump(dict(B=B,burj=[],roads=roads,red={},water=water,metro=[],station=[0,0],lm=lm),open(f"p_{n}.json","w"),separators=(",",":")); print(n,len(B),len(roads),len(water),lm,{k:at[k] for k in("a1630a0d","48d8a053","10190829","d1275ac3") if k in at})
