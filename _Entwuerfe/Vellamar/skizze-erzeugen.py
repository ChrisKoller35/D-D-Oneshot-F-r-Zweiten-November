# Erzeugt die Skizze "Vellamar von oben" als SVG (Norden oben, 1 px = 0,75 m).
# Aufruf: python3 -I skizze-erzeugen.py [Ausgabe.svg]
import math, random, sys
random.seed(7)
W,H=2700,2000
MAPW=2050

def dist_seg(p,a,b):
    (px,py),(ax,ay),(bx,by)=p,a,b
    dx,dy=bx-ax,by-ay
    L=dx*dx+dy*dy
    t=0 if L==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L))
    return math.hypot(px-(ax+t*dx),py-(ay+t*dy))
def dist_poly(p,pl):
    return min(dist_seg(p,pl[i],pl[i+1]) for i in range(len(pl)-1))
def nearest_angle(p,pls):
    best=None
    for pl in pls:
        for i in range(len(pl)-1):
            d=dist_seg(p,pl[i],pl[i+1])
            if best is None or d<best[0]:
                best=(d,math.degrees(math.atan2(pl[i+1][1]-pl[i][1],pl[i+1][0]-pl[i][0])))
    return best[1]
def inpoly(p,poly):
    x,y=p; c=False; n=len(poly)
    for i in range(n):
        x1,y1=poly[i]; x2,y2=poly[(i+1)%n]
        if (y1>y)!=(y2>y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
def path(pl,close=False):
    return "M"+" L".join(f"{x:.1f},{y:.1f}" for x,y in pl)+(" Z" if close else "")
def smooth(pl):
    d=f"M{pl[0][0]:.1f},{pl[0][1]:.1f}"
    for i in range(len(pl)-1):
        p0=pl[max(i-1,0)]; p1=pl[i]; p2=pl[i+1]; p3=pl[min(i+2,len(pl)-1)]
        c1=(p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6)
        c2=(p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6)
        d+=f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d
def smooth_closed(pl):
    n=len(pl); d=f"M{pl[0][0]:.1f},{pl[0][1]:.1f}"
    for i in range(n):
        p0=pl[(i-1)%n]; p1=pl[i]; p2=pl[(i+1)%n]; p3=pl[(i+2)%n]
        c1=(p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6)
        c2=(p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6)
        d+=f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d+" Z"
def plen(pl): return sum(math.hypot(pl[i+1][0]-pl[i][0],pl[i+1][1]-pl[i][1]) for i in range(len(pl)-1))
def at(pl,t):
    """Punkt und Winkel bei Anteil t (0..1) der Laenge."""
    L=plen(pl)*t
    for i in range(len(pl)-1):
        (x1,y1),(x2,y2)=pl[i],pl[i+1]; s=math.hypot(x2-x1,y2-y1)
        if L<=s or i==len(pl)-2:
            u=min(1,L/s) if s else 0
            return (x1+(x2-x1)*u,y1+(y2-y1)*u,math.degrees(math.atan2(y2-y1,x2-x1)))
        L-=s
def seg_x(a,b,c,d):
    (x1,y1),(x2,y2),(x3,y3),(x4,y4)=a,b,c,d
    den=(x1-x2)*(y3-y4)-(y1-y2)*(x3-x4)
    if abs(den)<1e-9: return None
    t=((x1-x3)*(y3-y4)-(y1-y3)*(x3-x4))/den
    u=-((x1-x2)*(y1-y3)-(y1-y2)*(x1-x3))/den
    if 0<=t<=1 and 0<=u<=1: return (x1+t*(x2-x1),y1+t*(y2-y1))
    return None

# ---------- Wasser ----------
RIVIN=[(2120,150),(1880,275),(1680,400),(1500,520)]            # Grauach, kommt von Nordosten
LAKE=[(330,1240),(470,1225),(600,1275),(720,1340),(820,1440),(900,1560),(905,1640),(840,1720),(700,1790),(540,1815),(380,1790),(230,1730),(120,1630),(80,1500),(120,1370),(210,1280)]
GRAUOUT=[(130,1500),(40,1470),(-60,1430)]                      # Grauach, fliesst nach Westen ab
KORNADER=[(545,1800),(560,1880),(590,1950),(612,2020)]        # Kanal nach Dunmar
A1=[(1500,520),(1330,570),(1120,650),(900,770),(700,910),(520,1070),(410,1230),(395,1265)]      # Lauter Faden
A2=[(1330,570),(1200,700),(1010,800),(900,930),(740,1010),(640,1150),(560,1265),(552,1295)]     # Krummer Faden
A3=[(1500,520),(1400,640),(1260,790),(1110,930),(960,1070),(820,1200),(700,1330),(685,1355)]    # Breiter Faden
A4=[(1400,640),(1390,800),(1320,960),(1220,1110),(1090,1250),(950,1380),(850,1470),(832,1492)]  # Stiller Faden
A5=[(1500,520),(1570,680),(1560,880),(1490,1080),(1370,1260),(1210,1420),(1040,1540),(900,1590),(875,1602)] # Ochsengraben
BLIND=[(748,1372),(840,1310),(920,1262),(985,1215)]            # Blinder Faden
ARMS=[(A1,30),(A2,16),(A3,36),(A4,16),(A5,20),(BLIND,12)]
CROSS=[[(800,840),(828,966)],[(610,990),(690,1080)],[(1010,800),(1110,930)],[(740,1010),(850,1050),(960,1070)],
       [(640,1150),(730,1190),(820,1200)],[(1185,860),(1355,880)],[(960,1070),(1050,1150),(1155,1180)],
       [(820,1200),(900,1300),(950,1380)],[(1390,800),(1565,850)],[(1310,985),(1495,1065)],[(1220,1110),(1430,1170)],
       [(1090,1250),(1210,1420)],[(950,1380),(1040,1540)]]
WATER=ARMS+[(c,8) for c in CROSS]
def wdist(p): return min(dist_poly(p,pl)-w/2 for pl,w in WATER)

# ---------- Wege ----------
MAINROAD=[(2120,545),(1900,640),(1750,780),(1670,950),(1590,1130),(1480,1290),(1370,1420),(1250,1580),(1150,1780),(1090,2020)]
SP_OCHS=[(1670,950),(1600,985),(1545,998)]
SP_TROCK=[(1370,1420),(1320,1385),(1292,1370)]
WESTROAD=[(856,772),(800,720),(680,640),(480,560),(250,500),(-20,470)]
OCHSENBR=[(1545,998),(1506,986)]; TROCKENBR=[(1292,1370),(1256,1340)]; RAUCHBR=[(882,806),(856,772)]
BOGEN=[(1074,990),(1036,950)]
T1=[(1256,1340),(1215,1265),(1168,1185)]
T2=[(1150,1160),(1140,1090),(1150,1036)]
T3=[(1115,1000),(1085,988),(1074,990)]
T4=[(1036,950),(1000,910),(965,868)]
T5=[(952,850),(905,815),(882,806)]
OG=[(1506,986),(1420,985),(1340,950)]
OG2=[(1315,940),(1240,975),(1185,1000)]
KAHNZ=[(1528,870),(1462,1068),(1345,1242),(1190,1396),(1030,1512),(915,1556)]
streets=[(T1,9),(T2,9),(T3,9),(T4,9),(T5,9),(OG,7),(OG2,7),(KAHNZ,6)]
lanes=[
 [(1290,610),(1160,675),(960,790),(860,870),(720,960),(580,1110),(490,1240)],   # Trommelgasse
 [(1410,590),(1300,690),(1160,800),(1085,862)],
 [(1000,905),(900,1010),(780,1110),(660,1230)],                                 # Reihergang
 [(1040,890),(1085,862)],
 [(1215,885),(1165,985)],[(1290,905),(1235,1005),(1165,1125)],[(1060,1040),(1115,1085),(1165,1125)],
 [(1480,880),(1410,1060),(1300,1220),(1160,1370),(1010,1480)],                  # Speichergasse
 [(1100,1150),(1010,1250),(900,1350),(845,1410)],                               # Binsenweg
 [(1010,1250),(960,1160)],
 [(1470,700),(1480,830)],
]
squares={'Trockener Platz':(1115,985,72,52),'Schuppenmarkt':(828,1388,46,32),'Jochplatz':(1440,965,50,34)}
special={7:(1122,955,54,26),8:(1218,925,54,40),9:(1228,1030,44,28),14:(1068,1452,54,32),15:(842,1350,38,26),16:(972,962,36,24),17:(462,1172,62,34)}
gardens=[(905,985,40,34),(830,1085,38,32),(745,1175,36,34),(700,1250,40,30)]
allst=[pl for pl,w in streets]+lanes

KIEL=[(1203,878),(1337,893),(1300,962),(1203,1107),(1146,1166),(1060,1138),(985,1070),(1110,950)]
KTOW=[(1203,878),(1337,893),(1300,962),(1203,1107),(1060,1138),(985,1070),(1110,950)]
D={
 'kiel':[[(1185,860),(1355,880),(1320,960),(1220,1110),(1155,1180),(1050,1150),(960,1070),(1110,930)]],
 'bug':[[(1500,530),(1572,680),(1566,848),(1392,800),(1400,645)]],
 'ochsen':[[(1392,800),(1566,850),(1560,880),(1490,1080),(1370,1260),(1210,1420),(1040,1540),(900,1590),(850,1470),(950,1380),(1090,1250),(1220,1110),(1320,960)]],
 'binsen':[[(960,1070),(1050,1150),(1155,1180),(1090,1250),(950,1380),(850,1470),(700,1330),(820,1200)]],
 'reiher':[[(1010,800),(1110,930),(960,1070),(820,1200),(700,1330),(560,1265),(640,1150),(740,1010),(900,930)]],
 'getoese':[[(1480,535),(1400,645),(1260,790),(1110,930),(1010,800),(1200,700),(1330,570)],
            [(1330,570),(1200,700),(1010,800),(900,930),(740,1010),(640,1150),(560,1265),(410,1230),(520,1070),(700,910),(900,770),(1120,650)]],
}
HAIN=[(1400,650),(1390,800),(1355,880),(1185,860),(1260,790)]
def district(p):
    if inpoly(p,LAKE): return None
    for n in ('kiel','bug','ochsen','binsen','reiher','getoese'):
        if any(inpoly(p,pg) for pg in D[n]): return n
    return None
conf={ # Raster, Hausgroesse, Streuung, Farben, Anteil
 'kiel':(14.5,(8,11.5),1.5,['#c98d5e','#d39a69','#bd8152'],1.0),
 'reiher':(20.5,(10,15),2.5,['#9aa0a8','#a9aeb5','#8a9099'],1.0),
 'getoese':(19.5,(9,14),3,['#b9a27c','#c4ad86','#a8926e'],0.93),
 'ochsen':(23,(12,18),2.5,['#b0785a','#bb8463','#a36c50'],0.98),
 'binsen':(15,(7,10.5),3.5,['#8c6f55','#997b5f','#7f644c'],1.0),
 'bug':(21,(10,14),3,['#8f97a3','#9ca3ae'],1.0),
}
CASTLE=(1452,612,64,74)
def in_rect(p,r,m=0):
    x,y=p; return r[0]-m<=x<=r[0]+r[2]+m and r[1]-m<=y<=r[1]+r[3]+m
def blocked(p,s,name):
    if wdist(p)<s/2+4: return True
    for pl,w in streets:
        if dist_poly(p,pl)<w/2+s/2+2: return True
    for pl in lanes:
        if dist_poly(p,pl)<2.5+s/2+1: return True
    for r in list(squares.values())+list(special.values())+gardens+[CASTLE]:
        if in_rect(p,r,s/2+3): return True
    if dist_poly(p,KIEL+[KIEL[0]])<s/2+7: return True
    if name=='kiel' and not inpoly(p,KIEL): return True
    return False
houses=[]; greens=[]
for name,(cell,(smin,smax),jit,cols,keep) in conf.items():
    y=500
    while y<1620:
        x=380
        while x<1600:
            p=(x+random.uniform(-jit,jit)+cell/2, y+random.uniform(-jit,jit)+cell/2)
            if district(p)==name and random.random()<keep:
                w=random.uniform(smin,smax); h=random.uniform(smin,smax); s=max(w,h)
                if not blocked(p,s,name):
                    if name=='reiher' and random.random()<0.14:
                        greens.append((p[0],p[1],w+5,h+5))
                    else:
                        rot=random.uniform(0,90) if name=='binsen' else nearest_angle(p,allst+[a for a,_ in ARMS])+random.uniform(-8,8)
                        houses.append((name,p[0],p[1],w,h,rot,random.choice(cols)))
            x+=cell
        y+=cell
counts={}
for h in houses: counts[h[0]]=counts.get(h[0],0)+1
print('Haeuser auf den Inseln:',counts,sum(counts.values()))

# ---------- Stelzen (im See) ----------
WALKS=[[(806,1432),(745,1470),(672,1500),(600,1522),(540,1532)],[(745,1470),(762,1540),(745,1610),(700,1660)],
       [(672,1500),(650,1440),(612,1398)],[(600,1522),(612,1590),(585,1650)],[(762,1540),(820,1560)],[(672,1500),(690,1570),(660,1640)],[(600,1522),(560,1460),(520,1420)],[(745,1610),(800,1640)],[(612,1590),(540,1600)]]
stelz=[]
for wl in WALKS:
    L=plen(wl); n=int(L/19)
    for k in range(1,n):
        x,y,a=at(wl,k/n)
        for side in (-1,1):
            if random.random()<0.9:
                px=x+math.cos(math.radians(a+90))*side*13; py=y+math.sin(math.radians(a+90))*side*13
                if inpoly((px,py),LAKE) and all(math.hypot(px-q[0],py-q[1])>11 for q in stelz) and all(dist_poly((px,py),w2)>7 for w2 in WALKS if w2 is not wl):
                    stelz.append((px,py,random.uniform(8,11),random.uniform(8,11),a+random.uniform(-6,6)))
print('Stelzen:',len(stelz))

# ---------- Vorstaedte ----------
def scatter(fn,bbox,cell,size,cols,rotfn=None,jit=3,keep=1.0):
    out=[]; x0,y0,x1,y1=bbox; y=y0
    while y<y1:
        x=x0
        while x<x1:
            p=(x+random.uniform(-jit,jit),y+random.uniform(-jit,jit))
            if fn(p) and random.random()<keep:
                w=random.uniform(*size); h=random.uniform(*size)
                out.append((p[0],p[1],w,h,rotfn(p) if rotfn else random.uniform(-20,20),random.choice(cols)))
            x+=cell
        y+=cell
    return out
def dry(p): return wdist(p)>14 and not inpoly(p,LAKE) and district(p) is None and dist_poly(p,RIVIN)>95
sub=[]
OR=[(1750,780),(1670,950),(1620,1060)]
def ochsenrast(p):
    d=min(dist_poly(p,OR),dist_poly(p,SP_OCHS)); return 9<d<56 and dry(p) and dist_poly(p,SP_OCHS)>8 and dist_poly(p,A5)>30
sub+=[('rast',)+h for h in scatter(ochsenrast,(1560,740),20,(11,16),['#b0785a','#bb8463'],rotfn=lambda p:nearest_angle(p,[OR,SP_OCHS])+random.uniform(-8,8),keep=0.78) ] if False else []
sub+=[('rast',)+h for h in scatter(ochsenrast,(1560,740,1830,1100),20,(11,16),['#b0785a','#bb8463'],rotfn=lambda p:nearest_angle(p,[OR,SP_OCHS])+random.uniform(-8,8),keep=0.64)]
TF=[(1500,1262),(1370,1420),(1290,1528)]
def trockenfuss(p):
    d=min(dist_poly(p,TF),dist_poly(p,SP_TROCK)); return 9<d<60 and dry(p) and dist_poly(p,SP_TROCK)>8 and dist_poly(p,A5)>32
sub+=[('trocken',)+h for h in scatter(trockenfuss,(1240,1230,1560,1560),20,(11,16),['#b9a27c','#c4ad86'],rotfn=lambda p:nearest_angle(p,[TF,SP_TROCK])+random.uniform(-8,8),keep=0.65)]
RU=[(856,772),(800,720),(680,640)]
def rauchufer(p):
    d=dist_poly(p,RU); return (8<d<52 or (dist_poly(p,A1)<62 and 690<p[0]<850)) and dry(p) and dist_poly(p,A1)>30 and d>8 and p[1]<900
sub+=[('rauch',)+h for h in scatter(rauchufer,(640,600,880,860),20,(10,14),['#8c6f55','#997b5f'],rotfn=lambda p:nearest_angle(p,[RU])+random.uniform(-10,10),keep=0.7)]
def joch(p):
    return 14<dist_poly(p,KORNADER)<70 and 1822<p[1]<1940 and dry(p)
sub+=[('joch',)+h for h in scatter(joch,(460,1822,680,1945),20,(10,14),['#b9a27c','#c4ad86'],keep=0.8)]
cs={}
for h in sub: cs[h[0]]=cs.get(h[0],0)+1
print('Vorstaedte:',cs)

# ---------- SVG ----------
o=[]; A=o.append
A(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Liberation Serif, DejaVu Serif, serif">')
A('''<defs>
<filter id="paper" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="4" seed="9"/><feColorMatrix values="0 0 0 0 0.45  0 0 0 0 0.33  0 0 0 0 0.15  0 0 0 0.22 0"/></filter>
<pattern id="grass" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M5 9 l2 -5 l2 5 M17 21 l2 -5 l2 5" stroke="#8a9a5b" stroke-width="1.1" fill="none" opacity=".5"/></pattern>
<pattern id="field" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(18)"><path d="M0 7 h14" stroke="#b39a52" stroke-width="1.4" opacity=".6"/></pattern>
<pattern id="field2" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(-62)"><path d="M0 7 h14" stroke="#b39a52" stroke-width="1.4" opacity=".6"/></pattern>
<pattern id="wave" width="60" height="30" patternUnits="userSpaceOnUse"><path d="M6 15 q7 -7 14 0 t14 0" stroke="#3f7396" stroke-width="1.4" fill="none" opacity=".45"/></pattern>
<pattern id="reed" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M4 14 v-9 M8 14 v-12 M12 14 v-8" stroke="#5d7a3c" stroke-width="1.3" fill="none"/></pattern>
<clipPath id="mapclip"><rect x="0" y="0" width="2050" height="2000"/></clipPath>
<style>
.lab{paint-order:stroke;stroke:#f3e6c4;stroke-width:7px;stroke-linejoin:round;fill:#2d2114}
.dist{font-size:29px;font-style:italic;font-weight:bold;letter-spacing:3px;text-anchor:middle}
.sq{font-size:19px;font-weight:bold;text-anchor:middle}
.gate{font-size:22px;font-weight:bold}
.sm{font-size:18px;font-style:italic}
.out{font-size:27px;font-style:italic;fill:#3d3320;text-anchor:middle;paint-order:stroke;stroke:#e6ddb0;stroke-width:6px;stroke-linejoin:round}
.riv{font-size:42px;font-style:italic;fill:#1f4f73;letter-spacing:9px;text-anchor:middle;paint-order:stroke;stroke:#bcd9ea;stroke-width:5px}
.arm{font-size:19px;font-style:italic;font-weight:bold;fill:#1f4f73;text-anchor:middle;paint-order:stroke;stroke:#f3e6c4;stroke-width:5px;stroke-linejoin:round}
.num{font-size:19px;font-weight:bold;fill:#fff;text-anchor:middle;font-family:Liberation Sans, DejaVu Sans, sans-serif}
.leg{font-size:24px;fill:#2d2114}
</style></defs>''')
A(f'<rect width="{W}" height="{H}" fill="#ead9ae"/>')
A('<g clip-path="url(#mapclip)">')
A(f'<rect width="{MAPW}" height="{H}" fill="#c3cc93" opacity=".6"/>')
A(f'<rect width="{MAPW}" height="{H}" fill="url(#grass)"/>')
fields=[((60,90,300,190),'field'),((430,60,330,170),'field2'),((90,640,260,200),'field2'),((880,90,300,170),'field'),
        ((1700,1150,300,200),'field2'),((1620,1420,360,230),'field'),((1350,1720,330,200),'field2'),((1730,1720,280,220),'field'),
        ((760,1840,280,140),'field2'),((60,1860,300,120),'field'),((420,330,280,170),'field'),((1900,820,140,220),'field')]
for (x,y,w,h),pat in fields:
    A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#dccf8d" opacity=".75"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="url(#{pat})" stroke="#9a8a52" stroke-width="1.5" stroke-dasharray="6 5"/>')
def tree(x,y,r=9): A(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#7f9a55" stroke="#4f6a35" stroke-width="1.3"/>')
for cx,cy,n,sp in [(1250,250,26,120),(170,1050,24,90),(1900,1560,10,60),(1550,1620,16,70),(300,300,10,50),(980,1700,12,60)]:
    for i in range(n):
        x=cx+random.gauss(0,sp*0.5); y=cy+random.gauss(0,sp*0.4)
        if dry((x,y)) and dist_poly((x,y),MAINROAD)>20: tree(x,y,random.uniform(8,13))
# Nasse Wiese, Ochsenweide
A('<path d="M1030,470 q150,-60 330,-10 q40,40 -60,70 q-120,60 -250,60 q-60,-50 -20,-120 Z" fill="#b7cc8a" stroke="#6f8648" stroke-width="2.5" stroke-dasharray="10 6"/>')
A('<rect x="1740" y="880" width="150" height="150" rx="18" fill="#b7cc8a" stroke="#6f8648" stroke-width="2.5" stroke-dasharray="10 6"/>')
# Strassen aussen
def road(pl,w):
    A(f'<path d="{smooth(pl)}" stroke="#8a7650" stroke-width="{w+3}" fill="none" stroke-linecap="round"/>')
    A(f'<path d="{smooth(pl)}" stroke="#d8c38f" stroke-width="{w}" fill="none" stroke-linecap="round"/>')
road(MAINROAD,18); road(WESTROAD,14); road(SP_OCHS,12); road(SP_TROCK,12)
# Stadtboden (Inseln)
FAN=A1[:-1]+[(470,1225),(600,1275),(720,1340),(820,1440),(900,1560)]+A5[::-1][2:]
A(f'<path d="{path(FAN,True)}" fill="#efe2bf"/>')
# Weidenhain
A(f'<path d="{path(HAIN,True)}" fill="#b7cc8a"/>')
for i in range(60):
    x=random.uniform(1190,1400); y=random.uniform(650,880)
    if inpoly((x,y),HAIN) and wdist((x,y))>14: tree(x,y,random.uniform(7,11))
for (x,y,w,h) in gardens: A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#9dbb74" stroke="#5d7a3c" stroke-width="2"/>')
for (x,y,w,h) in greens: A(f'<rect x="{x-w/2:.1f}" y="{y-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="5" fill="#a8c07e" stroke="#6f8648" stroke-width="1"/>')
for pl in lanes: A(f'<path d="{smooth(pl)}" stroke="#d8c38f" stroke-width="5" fill="none" stroke-linecap="round"/>')
for pl,w in streets: A(f'<path d="{smooth(pl)}" stroke="#cdb57c" stroke-width="{w}" fill="none" stroke-linecap="round"/>')
# See, Fluss, Arme
A(f'<path d="{smooth_closed(LAKE)}" fill="#9cc5de" stroke="#4f86ab" stroke-width="5"/>')
def water(pl,w,cap='round'):
    A(f'<path d="{smooth(pl)}" stroke="#4f86ab" stroke-width="{w+5}" fill="none" stroke-linecap="{cap}" stroke-linejoin="round"/>')
def water2(pl,w,cap='round'):
    A(f'<path d="{smooth(pl)}" stroke="#9cc5de" stroke-width="{w}" fill="none" stroke-linecap="{cap}" stroke-linejoin="round"/>')
allw=[(RIVIN,150),(GRAUOUT,130),(KORNADER,13)]+WATER
for pl,w in allw: water(pl,w)
A(f'<path d="{smooth_closed(LAKE)}" fill="#9cc5de"/>')
for pl,w in allw: water2(pl,w)
A(f'<path d="{smooth_closed(LAKE)}" fill="url(#wave)"/>')
A(f'<path d="{smooth(RIVIN)}" stroke="url(#wave)" stroke-width="130" fill="none"/>')
A(f'<path d="{smooth(GRAUOUT)}" stroke="url(#wave)" stroke-width="110" fill="none"/>')
# Schilf
for (x,y,w,h) in [(140,1640,120,60),(250,1730,150,50),(100,1360,70,90),(215,1262,110,40),(640,1770,150,40),(420,1790,90,28)]:
    A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="url(#reed)"/>')
# Treidelpfad Kornader
A(f'<path d="{smooth([(x+16,y) for x,y in KORNADER])}" stroke="#8a7650" stroke-width="3" fill="none" stroke-dasharray="7 5"/>')
# Sael
A('<ellipse cx="290" cy="1560" rx="46" ry="30" fill="#b7cc8a" stroke="#6f8648" stroke-width="2.5"/>')
A('<rect x="296" y="1548" width="16" height="14" fill="#7a3b2e" stroke="#2d2114" stroke-width="2"/>')
for i in range(8):
    x=258+(i%4)*9; y=1552+(i//4)*12
    A(f'<path d="M{x},{y} v8 M{x-3},{y+2} h6" stroke="#4a3826" stroke-width="1.4"/>')
for x,y in [(262,1542),(325,1572),(315,1540)]: tree(x,y,6)
# Wehre und Muehlen (Trommeln)
MILLT=[0.20,0.27,0.34,0.41,0.47]
mills=[]
for t in MILLT:
    x,y,a=at(A1,t); nx,ny=math.cos(math.radians(a+90)),math.sin(math.radians(a+90))
    if ny<0: nx,ny=-nx,-ny   # Suedufer
    A(f'<line x1="{x-nx*15:.0f}" y1="{y-ny*15:.0f}" x2="{x+nx*15:.0f}" y2="{y+ny*15:.0f}" stroke="#f6fbff" stroke-width="4"/>')
    mx,my=x+nx*27,y+ny*27; mills.append((mx,my))
    A(f'<rect x="{mx-12:.0f}" y="{my-9:.0f}" width="24" height="18" fill="#7a3b2e" stroke="#2d2114" stroke-width="2" transform="rotate({a:.0f} {mx:.0f} {my:.0f})"/><circle cx="{x+nx*11:.0f}" cy="{y+ny*11:.0f}" r="6" fill="none" stroke="#2d2114" stroke-width="2.5"/>')
# kleine Wehre in den anderen Armen
for arm,ts in ((A2,(0.2,0.5,0.8)),(A3,(0.25,0.72)),(A4,(0.15,0.45,0.75))):
    wv=dict(ARMS_ := [(id(a),w) for a,w in ARMS])[id(arm)]
    for t in ts:
        x,y,a=at(arm,t); nx,ny=math.cos(math.radians(a+90)),math.sin(math.radians(a+90))
        A(f'<line x1="{x-nx*wv/2:.0f}" y1="{y-ny*wv/2:.0f}" x2="{x+nx*wv/2:.0f}" y2="{y+ny*wv/2:.0f}" stroke="#f6fbff" stroke-width="3"/>')
# Stege: wo Gassen und Strassen Wasser kreuzen, dazu weitere in regelmaessigen Abstaenden
nsteg=0
def steg(x,y,ang,l,wd=5,col='#a3683f'):
    global nsteg; nsteg+=1
    dx,dy=math.cos(math.radians(ang))*l/2,math.sin(math.radians(ang))*l/2
    A(f'<line x1="{x-dx:.1f}" y1="{y-dy:.1f}" x2="{x+dx:.1f}" y2="{y+dy:.1f}" stroke="#2d2114" stroke-width="{wd+3}"/><line x1="{x-dx:.1f}" y1="{y-dy:.1f}" x2="{x+dx:.1f}" y2="{y+dy:.1f}" stroke="{col}" stroke-width="{wd}"/>')
done=[]
INNER=[(A1,30),(A2,16),(A3,36),(A4,16),(BLIND,12)]+[(c,8) for c in CROSS]
for pl in lanes+[s for s,_ in streets]:
    for i in range(len(pl)-1):
        for wl,ww in INNER:
            for j in range(len(wl)-1):
                X=seg_x(pl[i],pl[i+1],wl[j],wl[j+1])
                if X and all(math.hypot(X[0]-q[0],X[1]-q[1])>26 for q in done):
                    ang=math.degrees(math.atan2(pl[i+1][1]-pl[i][1],pl[i+1][0]-pl[i][0]))
                    wang=math.degrees(math.atan2(wl[j+1][1]-wl[j][1],wl[j+1][0]-wl[j][0]))
                    s=abs(math.sin(math.radians(ang-wang))) or 1
                    steg(X[0],X[1],ang,min(ww/max(s,0.5)+12,70)); done.append(X)
for wl,ww in INNER:
    L=plen(wl); n=max(1,int(L/78))
    for k in range(1,n+1):
        x,y,a=at(wl,(k-0.5)/n)
        if all(math.hypot(x-q[0],y-q[1])>40 for q in done) and district((x,y)) is not None or (wl is A1 and all(math.hypot(x-q[0],y-q[1])>40 for q in done) and 520<x<1300 and k%2==0):
            if all(math.hypot(x-m[0],y-m[1])>45 for m in mills):
                steg(x,y,a+90,ww+12,4); done.append((x,y))
print('Stege und Bruecken innen:',nsteg)
# Haeuser
def house(x,y,w,h,rot,col):
    A(f'<rect x="{x-w/2:.1f}" y="{y-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{col}" stroke="#4a3826" stroke-width="1" transform="rotate({rot:.0f} {x:.1f} {y:.1f})"/>')
for n,(x,y,w,h) in squares.items():
    A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#d9c48e" stroke="#8a7650" stroke-width="2"/>')
for (name,x,y,w,h,rot,col) in houses: house(x,y,w,h,rot,col)
for (name,x,y,w,h,rot,col) in sub: house(x,y,w,h,rot,col)
# Stelzen
for wl in WALKS:
    A(f'<path d="{path(wl)}" stroke="#5a3420" stroke-width="6" fill="none" stroke-linejoin="round" stroke-linecap="round"/><path d="{path(wl)}" stroke="#c9a06a" stroke-width="3.5" fill="none" stroke-linejoin="round" stroke-linecap="round"/>')
for (x,y,w,h,rot) in stelz: house(x,y,w,h,rot,random.choice(['#6f8f8a','#7b9b96','#64837e']))
A('<circle cx="533" cy="1533" r="10" fill="#f0c95a" stroke="#2d2114" stroke-width="2.5"/><circle cx="533" cy="1533" r="18" fill="none" stroke="#f0c95a" stroke-width="2" stroke-dasharray="3 5"/>')
# besondere Gebaeude
for n,(x,y,w,h) in special.items():
    A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5"/>')
A('<circle cx="1262" cy="935" r="9" fill="#5f5a52" stroke="#2d2114" stroke-width="2.5"/>')   # Glockenturm
A('<path d="M470,1215 q26,-12 50,0 q-26,12 -50,0 Z" fill="none" stroke="#2d2114" stroke-width="2"/>') # Werft: Rumpf
A('<rect x="566" y="1828" width="26" height="20" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5"/>')  # Zollhaus
A('<rect x="1596" y="722" width="30" height="22" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5"/>')  # Schleusenhaus
# Schleuse
lx,ly,la=at(A5,0.215)
A(f'<g transform="translate({lx:.0f},{ly:.0f}) rotate({la:.0f})"><rect x="-26" y="-13" width="52" height="26" fill="#bcd9ea" stroke="#2d2114" stroke-width="3"/><path d="M-26,-13 l8,13 l-8,13 M26,-13 l-8,13 l8,13" stroke="#2d2114" stroke-width="3" fill="none"/></g>')
# Hafenbecken: Kai, Kran, Speicher
A('<path d="M1036,1518 L916,1558 L908,1540 L1028,1500 Z" fill="#d9c48e" stroke="#8a7650" stroke-width="2"/>')
for i in range(4):
    x=1012-i*30; y=1492+i*10
    A(f'<rect x="{x-12}" y="{y-22}" width="24" height="16" fill="#7a3b2e" stroke="#2d2114" stroke-width="2" transform="rotate(-18 {x} {y})"/>')
A('<circle cx="962" cy="1534" r="8" fill="#8d6a4a" stroke="#2d2114" stroke-width="2"/><line x1="962" y1="1534" x2="972" y2="1566" stroke="#2d2114" stroke-width="3"/>')
def kahn(x,y,rot=0,l=40,col='#a07a50'):
    A(f'<path d="M{x-l/2},{y} q{l/2},-{l/5:.0f} {l},0 q-{l/2},{l/5:.0f} -{l},0 Z" fill="{col}" stroke="#2d2114" stroke-width="1.4" transform="rotate({rot:.0f} {x:.0f} {y:.0f})"/>')
for t in (0.08,0.33,0.52,0.7,0.86):
    x,y,a=at(A5,t); kahn(x,y,a,34)
for x,y,r in [(840,1640,20),(790,1700,-30),(640,1730,75),(330,1420,10),(170,1490,-15),(1820,300,-30),(-5,1445,-20),(585,1930,70)]: kahn(x,y,r,38)
for arm,ts in ((A3,(0.2,0.38,0.55,0.66,0.85)),(A1,(0.6,0.8)),(A2,(0.35,0.65)),(A4,(0.3,0.62))):
    for t in ts:
        x,y,a=at(arm,t); kahn(x+3,y+2,a,16,'#c9b07a')
for x,y,r in [(480,1420,20),(560,1610,-40),(400,1640,10),(700,1410,-20),(250,1400,30),(450,1720,0)]: kahn(x,y,r,15,'#c9b07a')
# Bootsmarkt
for i in range(7):
    x,y,a=at(A3,0.44+i*0.012); kahn(x+random.uniform(-8,8),y+random.uniform(-8,8),a+random.uniform(-30,30),13,'#e0b060')
# grosse Bruecken
def bridge(pl,w=16,col='#d9ccb0'):
    (x1,y1),(x2,y2)=pl
    A(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#2d2114" stroke-width="{w+6}"/><line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{w}"/>')
bridge(OCHSENBR,13); bridge(TROCKENBR,13); bridge(RAUCHBR,13); bridge(BOGEN,20)
for t in (0.2,0.5,0.8):   # Laeden auf dem Bogen
    x=BOGEN[0][0]+(BOGEN[1][0]-BOGEN[0][0])*t; y=BOGEN[0][1]+(BOGEN[1][1]-BOGEN[0][1])*t
    for s in (-1,1):
        A(f'<rect x="{x+s*9-4:.0f}" y="{y-s*8-4:.0f}" width="8" height="8" fill="#c98d5e" stroke="#2d2114" stroke-width="1"/>')
mx,my=(TROCKENBR[0][0]+TROCKENBR[1][0])/2,(TROCKENBR[0][1]+TROCKENBR[1][1])/2
A(f'<rect x="{mx-7:.0f}" y="{my-9:.0f}" width="14" height="18" fill="#b08a58" stroke="#2d2114" stroke-width="1.2" transform="rotate(40 {mx:.0f} {my:.0f})"/>')
# Mauer um den Kiel
A(f'<path d="{path(KIEL,True)}" fill="none" stroke="#2d2114" stroke-width="7" stroke-linejoin="round"/>')
for (x,y) in KTOW: A(f'<circle cx="{x}" cy="{y}" r="9" fill="#8d8474" stroke="#2d2114" stroke-width="2.5"/>')
def gate(p,b,big=True):
    x,y=p; s=15 if big else 10
    A(f'<rect x="{x-s:.1f}" y="{y-s*0.7:.1f}" width="{2*s}" height="{s*1.4:.1f}" fill="#6b2f24" stroke="#2d2114" stroke-width="3" transform="rotate({b} {x:.1f} {y:.1f})"/>')
gate((1506,986),15); gate((1256,1340),40); gate((882,806),55)
gate((1150,1166),-45,False); gate((1085,962),45,False); gate((1318,940),60,False); gate((1203,878),10,False)
# Burg Veshmar
cx,cy,cw,ch=CASTLE
A(f'<g transform="rotate(14 {cx+cw/2} {cy+ch/2})"><rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" fill="#d9ccb0" stroke="#2d2114" stroke-width="5"/><rect x="{cx+14}" y="{cy+20}" width="{cw-28}" height="{ch-40}" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5"/>')
for (x,y) in [(cx,cy),(cx+cw,cy),(cx,cy+ch),(cx+cw,cy+ch)]:
    A(f'<circle cx="{x}" cy="{y}" r="10" fill="#8d8474" stroke="#2d2114" stroke-width="2.5"/>')
A(f'<circle cx="{cx+cw/2}" cy="{cy+2}" r="13" fill="#5f5a52" stroke="#2d2114" stroke-width="3"/></g>')
# Kette
k1=(1497,570); k2=(1546,556)
A(f'<line x1="{k1[0]}" y1="{k1[1]}" x2="{k2[0]}" y2="{k2[1]}" stroke="#2d2114" stroke-width="3" stroke-dasharray="5 4"/>')
for (x,y) in (k1,k2): A(f'<rect x="{x-9}" y="{y-9}" width="18" height="18" fill="#8d8474" stroke="#2d2114" stroke-width="2.5"/>')
# Seetor
s1=(900,1566); s2=(912,1616)
A(f'<line x1="{s1[0]}" y1="{s1[1]}" x2="{s2[0]}" y2="{s2[1]}" stroke="#5a3420" stroke-width="4" stroke-dasharray="8 5"/>')
for (x,y) in (s1,s2): A(f'<circle cx="{x}" cy="{y}" r="11" fill="#8d8474" stroke="#2d2114" stroke-width="3"/>')
for i in range(3):
    x=940+i*34; y=1552-i*11
    A(f'<line x1="{x}" y1="{y}" x2="{x-12}" y2="{y+30}" stroke="#5a3420" stroke-width="5"/>')
# Fliessrichtung
def arrow(x,y,ang):
    A(f'<g transform="translate({x},{y}) rotate({ang})"><path d="M-26,0 L26,0 m-12,-8 l12,8 l-12,8" stroke="#1f4f73" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>')
arrow(1700,452,146); arrow(40,1492,198)

# ---- Nummern ----
# Alles in der Gruppe «namen» (Nummern und Beschriftung) laesst sich ausblenden: Karte ohne Namen.
N0=len(o); A('<g class="namen">')
def badge(n,x,y):
    A(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="15" fill="#1f3a5f" stroke="#fff" stroke-width="2"/><text class="num" x="{x:.0f}" y="{y+6.5:.0f}">{n}</text>')
badges={1:(1487,650),2:(1470,548),3:(1612,700),4:(1540,1030),5:(1300,1338),6:(905,770),7:(1149,968),8:(1240,945),9:(1250,1044),
        10:(1082,946),11:(mills[2][0]+4,mills[2][1]+30),12:(940,1610),13:(985,1482),14:(1095,1468),15:(861,1363),16:(990,974),17:(493,1189),18:(505,1562),19:(290,1612),20:(618,1838)}
for n,(x,y) in badges.items(): badge(n,x,y)

# ---- Beschriftung ----
def T(cls,x,y,s,rot=None,anchor=None,style=None):
    tr=f' transform="rotate({rot} {x} {y})"' if rot is not None else ''
    an=f' text-anchor="{anchor}"' if anchor else ''
    st=f' style="{style}"' if style else ''
    A(f'<text class="lab {cls}" x="{x}" y="{y}"{tr}{an}{st}>{s}</text>')
T('dist',1150,1092,'DER KIEL',style='font-size:25px')
T('dist',870,1120,'REIHERBANK',rot=-42,style='font-size:26px')
T('dist',1010,730,'DAS GETÖSE',rot=-29)
T('dist',1330,1150,'OCHSENUFER',rot=-52)
T('dist',985,1318,'DIE BINSEN',rot=-42,style='font-size:25px')
T('dist',1478,770,'DER BUG',style='font-size:22px')
T('dist',660,1585,'DIE STELZEN',style='font-size:24px')
T('sq',1151,1028,'Trockener Platz',style='font-size:15px')
T('sm',1300,770,'Weidenhain',anchor='middle')
T('sm',1118,928,'Der Bogen',anchor='end',style='font-size:17px')
T('sm',1040,1010,'Bootsmarkt',style='font-size:16px')
T('gate',1555,985,'Ochsentor',style='font-size:19px')
T('gate',1318,1392,'Trockentor',style='font-size:19px')
T('gate',842,766,'Rauchtor',anchor='end',style='font-size:19px')
T('sm',1568,548,'Die Kette')
T('sm',1640,772,'Schleuse')
T('sm',950,1650,'Seetor, das Becken')
def AR(arm,t,s,dy=-14,flip=False):
    x,y,a=at(arm,t)
    if flip: a+=180
    A(f'<text class="arm" x="{x:.0f}" y="{y+dy:.0f}" transform="rotate({a:.0f} {x:.0f} {y:.0f})">{s}</text>')
AR(A1,0.62,'Lauter Faden',-22,True); AR(A2,0.64,'Krummer Faden',-13,True); AR(A3,0.33,'Breiter Faden',7,True)
AR(A4,0.2,'Stiller Faden',-13,True); AR(A5,0.62,'OCHSENGRABEN',34,True); AR(BLIND,0.5,'Blinder Faden',-10,False)
def O(x,y,s,size=None,anchor=None,rot=None):
    st=f' style="font-size:{size or 27}px'+(f';text-anchor:{anchor}' if anchor else '')+'"'
    tr=f' transform="rotate({rot} {x} {y})"' if rot is not None else ''
    A(f'<text class="out" x="{x}" y="{y}"{st}{tr}>{s}</text>')
O(1500,470,'Burg Veshmar',24)
O(1790,1075,'OCHSENRAST',26); O(1815,1000,'Ochsenweide',20)
O(1520,1500,'TROCKENFUSS',26)
O(690,585,'RAUCHUFER',26)
O(430,1900,'ERSTES JOCH',24)
O(1190,455,'Nasse Wiese',22)
O(290,1512,'Sael',22)
O(545,1492,'Stelzenlicht',17,'end')
O(1960,600,'nach Rabenwacht →',22,'end')
O(1210,1975,'↓ Landstrasse nach Dunmar',22,'start')
O(640,1975,'↓ KORNADER, Wasserweg nach Dunmar',22,'start')
O(20,455,'← nach Dhurgan',22,'start')
A('<text class="riv" x="1800" y="345" transform="rotate(-31 1800 345)">GRAUACH</text>')
A('<text class="riv" x="60" y="1420" style="font-size:26px;letter-spacing:4px;text-anchor:start">GRAUACH</text>')
A('<text class="riv" x="430" y="1712" style="font-size:40px">ONDRASEE</text>')
A('</g>'); N1=len(o)
# Kompass
A('<g transform="translate(1950,1870)"><circle r="62" fill="#efe2bf" stroke="#2d2114" stroke-width="3"/><path d="M0,-52 L13,0 L0,52 L-13,0 Z" fill="#2d2114"/><path d="M0,-52 L13,0 L-13,0 Z" fill="#8a2d21"/><text y="-70" text-anchor="middle" font-size="34" font-weight="bold" fill="#2d2114">N</text></g>')
A('<g transform="translate(1560,1960)"><rect x="0" y="-12" width="133" height="12" fill="#2d2114"/><rect x="133" y="-12" width="134" height="12" fill="#efe2bf" stroke="#2d2114" stroke-width="2"/><rect x="0" y="-12" width="267" height="12" fill="none" stroke="#2d2114" stroke-width="2"/><text x="133" y="-22" text-anchor="middle" font-size="24" class="lab">200 m (650 Fuss)</text></g>')
A('</g>')
A(f'<rect width="{W}" height="{H}" class="papier" filter="url(#paper)"/>')
# ---- Legende ----
LX=2090
L0=len(o); A('<g class="legende">')
A(f'<rect x="{LX-20}" y="30" width="{W-LX-10}" height="{H-60}" rx="14" fill="#f3e6c4" stroke="#2d2114" stroke-width="3"/>')
A(f'<text x="{LX+10}" y="98" font-size="56" font-weight="bold" fill="#2d2114">Vellamar</text>')
A(f'<text x="{LX+10}" y="136" font-size="24" font-style="italic" fill="#4a3a22">Stadt am Wasser vor dem Krieg · Skizze von oben</text>')
items=[(1,'Wasserburg Veshmar'),(2,'Die Kette (zwei Kettentürme)'),(3,'Ochsenschleuse und Schleusenhaus'),(4,'Ochsentor und Ochsenbrücke'),(5,'Trockentor und Trockenbrücke'),(6,'Rauchtor und Rauchbrücke'),(7,'Ruderhaus (Rathaus)'),(8,'Tempel mit der Nebelglocke'),(9,'Spital «Zur Trockenen Decke»'),(10,'Der Bogen (Brücke mit Läden)'),(11,'Die fünf Trommeln (Mühlen)'),(12,'Seetor und das Becken (Hafen)'),(13,'Der Grosse Kran, Speicherzeile'),(14,'Kornhaus der Goldgarben'),(15,'Netzhaus am Schuppenmarkt'),(16,'Stangenhaus der Staker'),(17,'Werft Kielholz'),(18,'Das Stelzenlicht'),(19,'Sael, die Toteninsel'),(20,'Zollhaus am Ersten Joch')]
y=196
for n,s in items:
    A(f'<circle cx="{LX+28}" cy="{y-9}" r="17" fill="#1f3a5f" stroke="#fff" stroke-width="2"/><text class="num" x="{LX+28}" y="{y-2}" style="font-size:20px">{n}</text><text class="leg" x="{LX+62}" y="{y}">{s}</text>')
    y+=44
y+=12
A(f'<line x1="{LX}" y1="{y-30}" x2="{W-50}" y2="{y-30}" stroke="#2d2114" stroke-width="2"/>')
def leg(sym,s):
    global y
    A(sym.replace('YY',str(y-9))); A(f'<text class="leg" x="{LX+62}" y="{y}">{s}</text>'); y+=41
y+=10
leg(f'<line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#2d2114" stroke-width="7"/><circle cx="{LX+28}" cy="YY" r="9" fill="#8d8474" stroke="#2d2114" stroke-width="2.5"/>','Mauer um den Kiel, mit Turm')
leg(f'<rect x="{LX+10}" y="YY" width="36" height="24" fill="#6b2f24" stroke="#2d2114" stroke-width="3" transform="translate(0,-12)"/>','Tor oder Pforte')
leg(f'<line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#2d2114" stroke-width="8"/><line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#a3683f" stroke-width="5"/>','Steg aus Holz')
leg(f'<line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#2d2114" stroke-width="19"/><line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#d9ccb0" stroke-width="13"/>','Brücke aus Stein')
leg(f'<line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#9cc5de" stroke-width="16"/><line x1="{LX+28}" y1="YY" x2="{LX+28}" y2="YY" stroke="#f6fbff" stroke-width="4" transform="translate(0,0)"/><path d="M{LX+28},YY m0,-8 v16" stroke="#f6fbff" stroke-width="4"/>','Wehr (Stufe im Wasser)')
leg(f'<rect x="{LX+10}" y="YY" width="36" height="24" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5" transform="translate(0,-12)"/>','Wichtiges Gebäude')
leg(f'<rect x="{LX+10}" y="YY" width="36" height="24" fill="#d9c48e" stroke="#8a7650" stroke-width="2" transform="translate(0,-12)"/>','Platz oder Kai')
leg(f'<rect x="{LX+10}" y="YY" width="36" height="24" rx="6" fill="#9dbb74" stroke="#5d7a3c" stroke-width="2" transform="translate(0,-12)"/>','Garten, Hain oder Wiese')
leg(f'<rect x="{LX+10}" y="YY" width="36" height="24" rx="8" fill="url(#reed)" transform="translate(0,-12)"/>','Schilf')
leg(f'<path d="M{LX+8},YY q20,-9 40,0 q-20,9 -40,0 Z" fill="#a07a50" stroke="#2d2114" stroke-width="1.5"/>','Lastkahn, Stakboot')
leg(f'<path d="M{LX+6},YY h44 m-12,-8 l12,8 l-12,8" stroke="#1f4f73" stroke-width="3" fill="none"/>','Fliessrichtung')
y+=6
A(f'<text x="{LX}" y="{y}" font-size="21" font-style="italic" fill="#4a3a22">Dachfarben zeigen die Viertel.</text>')
A(f'<text x="{LX}" y="{y+28}" font-size="21" font-style="italic" fill="#4a3a22">Entwurf, nicht massstabsgenau bis aufs Haus.</text>')
A('</g>'); L1=len(o)
A('</svg>')
out=sys.argv[1] if len(sys.argv)>1 else 'Vellamar-Skizze-von-oben.svg'
open(out,'w').write("\n".join(o))
# Zweite Fassung ohne Namen: nur der Kartenteil, ohne Nummern, Beschriftung und Legende.
# Aufruf: python3 -I skizze-erzeugen.py mit-namen.svg ohne-namen.svg
if len(sys.argv)>2:
    b=o[:N0]+o[N1:L0]+o[L1:]
    b[0]=b[0].replace(f'viewBox="0 0 {W} {H}" width="{W}"',f'viewBox="0 0 {MAPW} {H}" width="{MAPW}"')
    assert f'width="{MAPW}"' in b[0]
    open(sys.argv[2],'w').write("\n".join(b))
