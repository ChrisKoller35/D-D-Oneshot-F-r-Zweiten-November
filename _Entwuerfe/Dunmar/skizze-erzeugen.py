import math, random, sys
random.seed(7)
# Aufruf: python3 skizze-erzeugen.py aus.svg [krieg]
# ohne «krieg»: Stadt vor dem Krieg (Nordvorstadt steht). Mit «krieg»: Brandstatt, Zeltstadt, Wendefeld.
KRIEG='krieg' in sys.argv[1:]
OUT=next((a for a in sys.argv[1:] if a.endswith('.svg')),'dunmar.svg')
W,H=2700,2000
CX,CY,R=1000,1000,600
def pt(b,r=R):
    a=math.radians(b); return (CX+r*math.sin(a), CY-r*math.cos(a))
def bearing(x,y):
    return (math.degrees(math.atan2(x-CX, CY-y)))%360
def dist_seg(p,a,b):
    (px,py),(ax,ay),(bx,by)=p,a,b
    dx,dy=bx-ax,by-ay
    L=dx*dx+dy*dy
    t=0 if L==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L))
    return math.hypot(px-(ax+t*dx),py-(ay+t*dy))
def dist_poly(p,pl):
    return min(dist_seg(p,pl[i],pl[i+1]) for i in range(len(pl)-1))
def inpoly(p,poly):
    x,y=p; c=False; n=len(poly)
    for i in range(n):
        x1,y1=poly[i]; x2,y2=poly[(i+1)%n]
        if (y1>y)!=(y2>y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
def path(pl,close=False):
    return "M"+" L".join(f"{x:.1f},{y:.1f}" for x,y in pl)+(" Z" if close else "")
def smooth(pl):
    # Catmull-Rom to bezier
    d=f"M{pl[0][0]:.1f},{pl[0][1]:.1f}"
    for i in range(len(pl)-1):
        p0=pl[max(i-1,0)]; p1=pl[i]; p2=pl[i+1]; p3=pl[min(i+2,len(pl)-1)]
        c1=(p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6)
        c2=(p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6)
        d+=f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d

# ---------- geometry ----------
KORNTOR=pt(0); HAMMERTOR=pt(270); SONNENTOR=pt(225); GERBERPF=pt(54)
OGITTER=pt(105); UGITTER=pt(38)
brook_out_s=[(1900,1330),(1760,1260),(1660,1200),OGITTER]
brook_in=[OGITTER,(1500,1085),(1445,965),(1412,845),(1400,720),(1386,610),UGITTER]
brook_out_n=[UGITTER,(1420,430),(1520,330),(1640,250),(1760,120)]
brook=brook_out_s+brook_in[1:]+brook_out_n[1:]
# Alte Mauer
AM_START=pt(196)
alte=[AM_START,(900,1400),(1015,1272),(1180,1212),(1335,1222)]
kron=[(1335,1222),(1420,1215),(1500,1262),(1548,1345),(1535,1440),(1470,1508),(1375,1525),(1300,1480),(1285,1390),(1300,1290)]
# Oberstadt polygon: alte mauer + kronburg west edge + ring arc back
ring_arc=[pt(b) for b in range(150,197,2)]
ober=alte+[(1268,1280),(1250,1400),(1275,1520)]+ring_arc
KM=(1000,960)  # Kornmarkt centre
rock=[(1310,1200),(1440,1185),(1545,1235),(1600,1340),(1590,1460),(1510,1550),(1380,1580),(1275,1520),(1250,1400),(1268,1280)]
squares={
 'Kornmarkt':(944,923,112,74),
 'Torplatz':(962,455,76,76),
 'Hammerplatz':(585,948,40,40),
 'Sonnenplatz':(700,1250,56,38),
 'Kronplatz':(1105,1300,76,56),
 'Tempelhof':(1120,1405,56,56),
 'Brunnenhof':(1235,665,20,20),
}
koenigsweg=[KORNTOR,(1000,455),(1000,531),(1000,923)]
koenigsweg2=[(1000,997),(1008,1150),(1015,1272),(1060,1310),(1105,1328)]
rampe=[(1181,1328),(1240,1345),(1300,1372)]
hammerstr=[HAMMERTOR,(585,968),(625,968),(944,962)]
sonnenstr=[SONNENTOR,(700,1290),(756,1250),(860,1120),(950,997)]
muehlg=[(1056,960),(1230,955),(1440,962)]
streets=[(koenigsweg,12),(koenigsweg2,12),(rampe,9),(hammerstr,8),(sonnenstr,8),(muehlg,8)]
# secondary lanes (drawn thin)
lanes=[
 [(1000,531),(1120,600),(1245,675),(1386,700)],          # Torplatz -> Winkel -> brook
 [pt(54,588),(1400,720)],                                # Gerberpforte lane
 [(1245,685),(1230,955)],                                # Winkel -> Muehlgasse
 [(1230,955),(1240,1100),(1290,1213)],                   # to Tempelpforte
 [(820,560),(700,700),(605,948)],                        # Tor -> Hammer
 [(605,988),(650,1120),(720,1250)],                      # Hammer -> Sonnen
 [(728,1288),(820,1420),(900,1400)],                     # Sonnen along Alte Mauer
 [(944,940),(800,800),(820,560)],                        # Markt -> NW
 [(1056,940),(1150,800),(1120,600)],                     # Markt -> NE
 [(1143,1356),(1148,1380),(1148,1405)],                  # Kronplatz -> Tempelhof
 [(1000,1150),(900,1200),(860,1120)],
 [(1440,962),(1520,1000),(1575,1010)],                   # bridge to Bleichwiese
]
special={ # number: (x,y,w,h,label)
 4:(1090,1262,50,30), 5:(1190,1300,36,40), 6:(1010,1345,44,34), 7:(1182,1398,52,64),
 8:(925,1450,46,36), 9:(960,885,60,32), 10:(1064,925,30,70), 11:(900,925,36,74),
 12:(1048,455,70,44), 13:None, 14:(540,935,38,34), 15:(1290,985,54,40),
 17:(640,1300,48,34), 18:(890,1030,34,26), 20:(1136,452,54,46),
}
speicher=[(790+i*24,470,18,46) for i in range(7)]
mills=[(1512,1092),(1450,985),(1415,850),(1402,735)]
bleich=(1470,890,100,62)
uebung=(1048,505,70,34)
tempelgarten=(1300,1400,0,0)
gardens=[(1130,1476,90,34),(1190,1232,60,30)]

def in_rect(p,r,m=0):
    x,y=p; return r[0]-m<=x<=r[0]+r[2]+m and r[1]-m<=y<=r[1]+r[3]+m

def district(p):
    x,y=p
    r=math.hypot(x-CX,y-CY)
    if r>R-30: return None
    if inpoly(p,rock) or dist_poly(p,rock+[rock[0]])<14: return None
    if inpoly(p,ober): return 'ober'
    if dist_poly(p,alte)<16: return None
    if math.hypot(x-KM[0],y-KM[1])<205: return 'markt'
    b=bearing(x,y)
    bx=min(brook_in,key=lambda q:abs(q[1]-y))[0]
    if b>=318 or b<20: return 'tor'
    if 20<=b<80:
        return 'winkel' if (x<bx-70 or y<600 and x<bx-40) else 'muehl'
    if 80<=b<160: return 'muehl'
    if 196<=b<248: return 'sonnen'
    if 160<=b<196: return 'sonnen'
    return 'hammer'

conf={ # cell, (min,max) size, jitter, colours
 'ober':(27,(14,21),3,['#b9a27c','#c4ad86','#a8926e']),
 'markt':(21,(12,17),3,['#c98d5e','#d39a69','#bd8152']),
 'tor':(23,(13,19),3,['#b79a72','#a98d66','#c2a57c']),
 'hammer':(23,(13,17),1,['#9a9a98','#a8a8a4','#8c8c8a']),
 'muehl':(21,(11,16),3,['#b87a55','#c48862','#a96e4c']),
 'winkel':(14,(8,11),4,['#8c6f55','#997b5f','#7f644c']),
 'sonnen':(21,(11,16),3,['#d9b36a','#e0bd78','#cfa85e']),
}
houses=[]; greens=[]
def blocked(p,s):
    for pl,w in streets:
        if dist_poly(p,pl)<w/2+s/2+2: return True
    for pl in lanes:
        if dist_poly(p,pl)<3+s/2+1: return True
    if dist_poly(p,brook_in)<9+s/2: return True
    for r in squares.values():
        if in_rect(p,r,s/2+3): return True
    for v in special.values():
        if v and in_rect(p,v,s/2+3): return True
    for r in speicher+[bleich,uebung]+gardens:
        if in_rect(p,r,s/2+3): return True
    for m in mills:
        if math.hypot(p[0]-m[0],p[1]-m[1])<16+s/2: return True
    return False
for name,(cell,(smin,smax),jit,cols) in conf.items():
    y=CY-R
    while y<CY+R:
        x=CX-R
        while x<CX+R:
            p=(x+random.uniform(-jit,jit)+cell/2, y+random.uniform(-jit,jit)+cell/2)
            if district(p)==name:
                w=random.uniform(smin,smax); h=random.uniform(smin,smax)
                s=max(w,h)
                if not blocked(p,s):
                    if name=='ober' and random.random()<0.2:
                        greens.append((p[0],p[1],w+6,h+6))
                    else:
                        if name=='hammer': rot=0
                        elif name=='winkel': rot=random.uniform(0,90)
                        elif name=='ober': rot=random.choice([0,0,8,-8])
                        else: rot=bearing(*p)+random.uniform(-10,10)
                        houses.append((name,p[0],p[1],w,h,rot,random.choice(cols)))
            x+=cell
        y+=cell
counts={}
for h in houses: counts[h[0]]=counts.get(h[0],0)+1
print(counts, sum(counts.values()))

# ---------- svg ----------
o=[]
A=o.append
A(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Liberation Serif, DejaVu Serif, serif">')
A('''<defs>
<filter id="paper" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="4" seed="3"/><feColorMatrix values="0 0 0 0 0.45  0 0 0 0 0.33  0 0 0 0 0.15  0 0 0 0.22 0"/></filter>
<pattern id="grass" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M5 9 l2 -5 l2 5 M17 21 l2 -5 l2 5" stroke="#8a9a5b" stroke-width="1.1" fill="none" opacity=".55"/></pattern>
<style>
.lab{paint-order:stroke;stroke:#f3e6c4;stroke-width:7px;stroke-linejoin:round;fill:#2d2114}
.dist{font-size:34px;font-style:italic;font-weight:bold;letter-spacing:3px;text-anchor:middle}
.dl{font-size:27px;letter-spacing:1.5px}
.sq{font-size:21px;font-weight:bold;text-anchor:middle}
.gate{font-size:24px;font-weight:bold}
.sm{font-size:19px;font-style:italic}
.out{font-size:28px;font-style:italic;fill:#4a3a22;text-anchor:middle;paint-order:stroke;stroke:#ead9ae;stroke-width:6px}
.gen{display:none}
.num{font-size:19px;font-weight:bold;fill:#fff;text-anchor:middle;font-family:Liberation Sans, DejaVu Sans, sans-serif}
.leg{font-size:25px;fill:#2d2114}
</style></defs>''')
A(f'<rect width="{W}" height="{H}" fill="#ead9ae"/>')
A(f'<rect width="{W}" height="{H}" filter="url(#paper)"/>')
# green land west / fields north
A('<path d="M0,0 L900,0 L760,260 L520,470 L330,760 L300,1100 L420,1500 L700,1800 L780,2000 L0,2000 Z" fill="#b9c48a" opacity=".55"/>')
A('<path d="M0,0 L900,0 L760,260 L520,470 L330,760 L300,1100 L420,1500 L700,1800 L780,2000 L0,2000 Z" fill="url(#grass)"/>')
# mountains south / southeast
def mountain(x,y,s):
    return (f'<path d="M{x-s},{y} L{x-s*0.15},{y-s*1.25} L{x+s*0.2},{y-s*0.8} L{x+s*0.5},{y-s*1.05} L{x+s*1.1},{y} Z" fill="#b5aa98" stroke="#5a4c3a" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<path d="M{x-s*0.15},{y-s*1.25} L{x-s*0.3},{y-s*0.55} L{x+s*0.05},{y-s*0.75} L{x+s*0.1},{y-s*0.2}" fill="none" stroke="#5a4c3a" stroke-width="1.6"/>')
ms=[]
for i in range(60):
    x=random.uniform(820,2040); y=random.uniform(1500,2010)
    lim=1640+ (0 if x>1500 else (1500-x)*0.25)
    if x>1560: lim=1500-(x-1560)*0.45
    if y>lim+60: ms.append((y,x,random.uniform(55,95)))
for i in range(22):
    x=random.uniform(1720,2040); y=random.uniform(900,1500)
    if x>1700+ (1500-y)*0.0 and math.hypot(x-CX,y-CY)>760 and y>1380-(x-1720)*1.3: ms.append((y,x,random.uniform(50,85)))
for y,x,s in sorted(ms): A(mountain(x,y,s))
# roads outside
A(f'<path d="{smooth([KORNTOR,(1000,300),(985,150),(1000,0)])}" stroke="#c9b07a" stroke-width="22" fill="none"/>')
A(f'<path d="{smooth([HAMMERTOR,(300,1010),(150,980),(0,1000)])}" stroke="#c9b07a" stroke-width="18" fill="none"/>')
A(f'<path d="{smooth([SONNENTOR,(480,1520),(430,1680),(520,1840),(600,2000)])}" stroke="#c9b07a" stroke-width="18" fill="none"/>')
A(f'<path d="{smooth([GERBERPF,(1560,580),(1640,520)])}" stroke="#c9b07a" stroke-width="10" fill="none"/>')
# brook
A(f'<path d="{smooth(brook)}" stroke="#5f93b8" stroke-width="13" fill="none" stroke-linecap="round"/>')
A(f'<path d="{smooth(brook)}" stroke="#a9cde3" stroke-width="6" fill="none" stroke-linecap="round"/>')
# ditch (ring) - skip arc at Kronfels
def arc(b1,b2,r,step=2):
    bs=[]; b=b1
    while b<=b2: bs.append(pt(b%360,r)); b+=step
    return bs
A(f'<path d="{path(arc(160,360+118,R+26))}" stroke="#9c8a63" stroke-width="16" fill="none" opacity=".75"/>')
# city ground
A(f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="#efe2bf"/>')
# Kronfels rock
rock=[(1310,1200),(1440,1185),(1545,1235),(1600,1340),(1590,1460),(1510,1550),(1380,1580),(1275,1520),(1250,1400),(1268,1280)]
A(f'<path d="{path(rock,True)}" fill="#a79f90" stroke="#5a4c3a" stroke-width="3" stroke-linejoin="round"/>')
for i in range(len(rock)):
    x1,y1=rock[i]; x2,y2=rock[(i+1)%len(rock)]
    for t in (0.25,0.5,0.75):
        x=x1+(x2-x1)*t; y=y1+(y2-y1)*t
        dx,dy=1410-x,1385-y; L=math.hypot(dx,dy)
        A(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x+dx/L*22:.0f}" y2="{y+dy/L*22:.0f}" stroke="#5a4c3a" stroke-width="1.6"/>')
# oberstadt tint
A(f'<path d="{path(ober,True)}" fill="#e3d4a6" opacity=".9"/>')
A(f'<path d="{smooth(brook_in)}" stroke="#5f93b8" stroke-width="13" fill="none" stroke-linecap="round"/>')
A(f'<path d="{smooth(brook_in)}" stroke="#a9cde3" stroke-width="6" fill="none" stroke-linecap="round"/>')
# special open areas
x,y,w,h=bleich; A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#b7cc8a" stroke="#6f8648" stroke-width="2"/>')
for (x,y,w,h) in gardens: A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#9dbb74" stroke="#5d7a3c" stroke-width="2"/>')
x,y,w,h=uebung; A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#e2cf9c" stroke="#8a7650" stroke-width="2" stroke-dasharray="5 4"/>')
for (x,y,w,h) in greens: A(f'<rect x="{x-w/2:.1f}" y="{y-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="5" fill="#a8c07e" stroke="#6f8648" stroke-width="1"/>')
# streets
A(f'<circle cx="{CX}" cy="{CY}" r="{R-15}" fill="none" stroke="#d8c38f" stroke-width="7"/>')
for pl in lanes: A(f'<path d="{smooth(pl)}" stroke="#d8c38f" stroke-width="6" fill="none" stroke-linecap="round"/>')
for pl,w in streets: A(f'<path d="{smooth(pl)}" stroke="#cdb57c" stroke-width="{w}" fill="none" stroke-linecap="round"/>')
for n,(x,y,w,h) in squares.items(): A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#d9c48e" stroke="#8a7650" stroke-width="2"/>')
# houses
for (name,x,y,w,h,rot,col) in houses:
    A(f'<rect x="{x-w/2:.1f}" y="{y-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{col}" stroke="#4a3826" stroke-width="1" transform="rotate({rot:.0f} {x:.1f} {y:.1f})"/>')
# special buildings
for n,v in special.items():
    if not v: continue
    x,y,w,h=v; A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5"/>')
A('<rect x="1152" y="466" width="22" height="18" fill="#d9c48e" stroke="#2d2114" stroke-width="1.5"/>')  # Fechthof der Akademie
for (x,y,w,h) in speicher: A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#7a3b2e" stroke="#2d2114" stroke-width="2"/>')
for (x,y) in mills:
    A(f'<rect x="{x-11}" y="{y-9}" width="22" height="18" fill="#7a3b2e" stroke="#2d2114" stroke-width="2"/><circle cx="{x-16}" cy="{y}" r="7" fill="none" stroke="#2d2114" stroke-width="2.5"/>')
# Kronburg
kwall=[(1340,1262),(1420,1250),(1492,1285),(1528,1350),(1518,1428),(1462,1482),(1380,1496),(1318,1458),(1305,1385),(1315,1310)]
A(f'<path d="{path(kwall,True)}" fill="#d9ccb0" stroke="#2d2114" stroke-width="7" stroke-linejoin="round"/>')
for (x,y) in kwall: A(f'<circle cx="{x}" cy="{y}" r="9" fill="#8d8474" stroke="#2d2114" stroke-width="2.5"/>')
A('<rect x="1385" y="1318" width="74" height="46" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5"/>')   # Palas
A('<rect x="1400" y="1364" width="30" height="40" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5"/>')
A('<rect x="1345" y="1410" width="50" height="26" fill="#8d6a4a" stroke="#2d2114" stroke-width="2"/>')
A('<rect x="1440" y="1425" width="34" height="34" fill="#5f5a52" stroke="#2d2114" stroke-width="3"/>')   # Grauer Turm
A('<circle cx="1478" cy="1300" r="19" fill="#8d8474" stroke="#2d2114" stroke-width="3"/><circle cx="1478" cy="1300" r="9" fill="none" stroke="#2d2114" stroke-width="2"/>')   # Greifenturm
A('<rect x="1322" y="1322" width="40" height="64" rx="8" fill="#9dbb74" stroke="#5d7a3c" stroke-width="2"/>')  # Koenigsgarten
A('<rect x="1296" y="1362" width="16" height="22" fill="#5f5a52" stroke="#2d2114" stroke-width="2.5"/>') # Torhaus
# Alte Mauer
A(f'<path d="{path(alte)}" fill="none" stroke="#4a3826" stroke-width="7" stroke-linejoin="round"/>')
for i,(x,y) in enumerate(alte[1:-1]+[(858,1488),(958,1336),(1098,1241),(1258,1217)]):
    A(f'<rect x="{x-8}" y="{y-8}" width="16" height="16" fill="#8d8474" stroke="#2d2114" stroke-width="2.5"/>')
# Ringmauer (gap at Kronfels where the rock/castle wall takes over)
A(f'<path d="{path(arc(160,360+118,R))}" fill="none" stroke="#2d2114" stroke-width="10" stroke-linejoin="round"/>')
A(f'<path d="{path([pt(118),(1548,1300)])}" stroke="#2d2114" stroke-width="10"/>')
A(f'<path d="{path([pt(160),(1300,1500)])}" stroke="#2d2114" stroke-width="10"/>')
tb=[i*15 for i in range(24)]
for b in tb:
    if 118<b<160: continue
    x,y=pt(b)
    A(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="13" fill="#8d8474" stroke="#2d2114" stroke-width="3"/>')
# gates
def gate(p,b,big=True):
    x,y=p; s=22 if big else 13
    A(f'<rect x="{x-s:.1f}" y="{y-s*0.7:.1f}" width="{2*s}" height="{s*1.4:.1f}" fill="#6b2f24" stroke="#2d2114" stroke-width="3" transform="rotate({b} {x:.1f} {y:.1f})"/>')
gate(KORNTOR,0); gate(HAMMERTOR,270); gate(SONNENTOR,225); gate(GERBERPF,54,False)
gate((1015,1272),-40,False); gate((1290,1218),5,False)
for g in (OGITTER,UGITTER):
    A(f'<circle cx="{g[0]:.1f}" cy="{g[1]:.1f}" r="11" fill="#a9cde3" stroke="#2d2114" stroke-width="3"/><path d="M{g[0]-7:.1f},{g[1]:.1f} h14 M{g[0]:.1f},{g[1]-7:.1f} v14" stroke="#2d2114" stroke-width="2"/>')
# ballistae near Korntor
for b in (345,330,15,30):
    x,y=pt(b); A(f'<path d="M{x-6:.1f},{y:.1f} h12 M{x:.1f},{y-6:.1f} v12" stroke="#fff" stroke-width="3"/>')

# ---- outside: Brandstatt ----
for i in range(150):
    x=random.uniform(780,1230); y=random.uniform(150,355)
    if abs(x-1000)<24: continue
    if math.hypot(x-CX,y-CY)<R+60: continue
    if not KRIEG or (i%5==0 and i<25):
        A(f'<rect x="{x:.0f}" y="{y:.0f}" width="15" height="12" fill="#b79a72" stroke="#4a3826" stroke-width="1"/>')
    elif i%2:
        A(f'<rect x="{x:.0f}" y="{y:.0f}" width="15" height="12" fill="none" stroke="#3a3330" stroke-width="1.6" stroke-dasharray="4 3"/>')
    else:
        A(f'<path d="M{x:.0f},{y+10:.0f} l7,-12 l7,12 z" fill="#f4efe0" stroke="#4a3826" stroke-width="1.3"/>')
# Sonnenvorstadt
for i in range(110):
    t=random.random(); 
    px=SONNENTOR[0]-40-t*110+random.uniform(-55,55); py=SONNENTOR[1]+45+t*230+random.uniform(-40,40)
    if math.hypot(px-CX,py-CY)<R+55: continue
    if dist_poly((px,py),[SONNENTOR,(480,1520),(430,1680)])<16: continue
    A(f'<rect x="{px:.0f}" y="{py:.0f}" width="16" height="13" fill="#d9b36a" stroke="#4a3826" stroke-width="1" transform="rotate({random.uniform(-30,30):.0f} {px:.0f} {py:.0f})"/>')
# Hammeranger
for i in range(22):
    px=random.uniform(170,330); py=random.uniform(880,1130)
    if abs(py-1000)<22: continue
    A(f'<rect x="{px:.0f}" y="{py:.0f}" width="18" height="14" fill="#b79a72" stroke="#4a3826" stroke-width="1"/>')
A('<rect x="190" y="760" width="120" height="80" fill="none" stroke="#6b5636" stroke-width="2.5" stroke-dasharray="8 5"/>')  # Viehmarkt
A('<rect x="170" y="1170" width="130" height="95" rx="8" fill="#c7cf9e" stroke="#6b5636" stroke-width="2"/>')  # Friedhof
for i in range(28):
    x=180+ (i%7)*17+6; y=1182+(i//7)*20
    A(f'<path d="M{x},{y} v10 M{x-4},{y+3} h8" stroke="#4a3826" stroke-width="1.6"/>')
# Gerbergrund
for i in range(18):
    px=random.uniform(1500,1680); py=random.uniform(330,560)
    if math.hypot(px-CX,py-CY)<R+50: continue
    if dist_poly((px,py),brook_out_n)<22: continue
    A(f'<rect x="{px:.0f}" y="{py:.0f}" width="16" height="13" fill="#8c6f55" stroke="#4a3826" stroke-width="1"/>')
A('<circle cx="1700" cy="470" r="15" fill="none" stroke="#2d2114" stroke-width="3"/><path d="M1700,459 v22 M1691,465 h18" stroke="#2d2114" stroke-width="3"/>')

# ---- numbers ----
def badge(n,x,y):
    A(f'<circle cx="{x}" cy="{y}" r="15" fill="#1f3a5f" stroke="#fff" stroke-width="2"/><text class="num" x="{x}" y="{y+6.5}">{n}</text>')
badges={1:(1422,1341),2:(1457,1442),3:(1478,1300),4:(1115,1277),5:(1208,1320),6:(1032,1362),7:(1208,1430),8:(948,1468),
        9:(990,901),10:(1079,960),11:(918,962),12:(1083,477),13:(871,493),14:(559,952),15:(1317,1005),
        17:(664,1317),18:(907,1043),19:(1700,512),20:(1163,475)}
for n,(x,y) in badges.items(): badge(n,x,y)
for (x,y) in mills: badge(16,x+24,y-2)

# ---- labels ----
def T(cls,x,y,s,rot=None,anchor=None):
    tr=f' transform="rotate({rot} {x} {y})"' if rot is not None else ''
    an=f' text-anchor="{anchor}"' if anchor else ''
    A(f'<text class="lab {cls}" x="{x}" y="{y}"{tr}{an}>{s}</text>')
T('dist',1000,640,'KAR THOREN')
T('dist',1222,762,'DIE SKERRA')
T('dist',640,830,'DHUR BARAN')
T('dist',1000,1085,'MERAVELL')
T('dist',1265,1120,'YS THAREN')
T('dist',760,1375,'SOLENNE',rot=-48)
T('dist',1010,1440,'SIL ATHAR')
T('dist',1420,1560,'HALVARETH')
T('sq',1000,1016,'Ährenmarkt')
T('sq',1000,548,'Wagenrast')
T('sq',605,1008,'Ambossplatz')
T('sq',745,1240,'Messingsonne')
T('sq',1143,1378,'Schwurplatz')
T('sq',1148,1398,'Glockenhof')
T('sm',1268,662,'Klarer Brunnen')
T('sm',1520,878,'Weisse Wiese',anchor='middle')
T('sm',1245,945,'Rädergasse',anchor='middle')
T('sm',770,955,'Erzweg',anchor='middle')
T('sm',850,1165,'Glanzweg',rot=-50,anchor='middle')
T('sm',1018,780,'Königsweg',rot=90,anchor='middle')
T('sm',1392,790,'Ysra',rot=84,anchor='middle')
T('sm',1120,1205,'Alte Mauer',rot=-18,anchor='middle')
T('sm',1040,1262,'Silbertor')
T('sm',1300,1195,'Glockenpforte',anchor='middle')
T('gate',1000,372,'Eisenmaul',anchor='middle')
T('gate',372,985,'Ambosstor',anchor='end')
T('gate',545,1462,'Lichtpforte',anchor='end')
T('gate',1512,640,'Henkerspforte')
T('sm',1618,1150,'Oberes Gitter')
T('sm',1300,505,'Unteres Gitter',anchor='end')
# Beschriftung ausserhalb der Mauer: nm = Eigenname, gen = allgemeine Bezeichnung (in der Skizze aus, in der Karte per Knopf), dir = Wegweiser
def O(cls,x,y,s,fs=None,anchor=None):
    st=f' style="font-size:{fs}px"' if fs else ''
    an=f' text-anchor="{anchor}"' if anchor else ''
    A(f'<text class="out {cls}" x="{x}" y="{y}"{st}{an}>{s}</text>')
if KRIEG:
    O('nm',1000,120,'Brandstatt (abgebrannte Nordvorstadt)')
    O('nm',1000,152,'Zeltstadt der Flüchtlinge',22)
    O('nm',560,210,'Wendefeld')
else:
    O('nm',1000,120,'Nordvorstadt')
    O('nm',560,210,'Festwiese')
O('nm',245,745,'Viehmarkt')
O('nm',235,900,'Hufgrund',24)
O('nm',235,1295,'Stiller Acker')
O('nm',360,1700,'Späteinkehr')
O('nm',1690,330,'Galgengrund')
O('nm',1790,478,'Richtplatz',22)
O('nm',1500,1860,'SÜDBERGE','40px;letter-spacing:6')
O('nm',1850,1235,'Ysra',20)
O('gen',1000,120,'Vorstadt')
O('gen',560,210,'Festwiese')
O('gen',245,745,'Viehmarkt')
O('gen',235,900,'kleine Siedlung',24)
O('gen',235,1295,'Friedhof')
O('gen',360,1700,'Vorstadt')
O('gen',1690,330,'kleine Siedlung')
O('gen',1790,478,'Richtplatz',22)
O('gen',1500,1860,'BERGE','40px;letter-spacing:6')
O('gen',1850,1235,'Bach',20)
O('gen',300,430,'Felder')
O('gen',190,1560,'Felder')
O('gen',1440,190,'Felder')
O('gen',1840,740,'Felder')
O('dir',1090,40,'nach Burg Rabenwacht ↑',22,'start')
O('dir',95,960,'← nach Dhurgan',22)
O('dir',690,1960,'↓ Lichtpass, nach Sildoras',22,'start')
A('<text class="lab sm" x="1000" y="418" text-anchor="middle" style="font-size:16px">+ = Ballisten</text>')

# compass
A('<g transform="translate(1900,170)"><circle r="62" fill="#efe2bf" stroke="#2d2114" stroke-width="3"/><path d="M0,-52 L13,0 L0,52 L-13,0 Z" fill="#2d2114"/><path d="M0,-52 L13,0 L-13,0 Z" fill="#8a2d21"/><text y="-70" text-anchor="middle" font-size="34" font-weight="bold" fill="#2d2114">N</text></g>')
# scale: 1000 m = 1200 px -> 200 m = 240 px
A('<g transform="translate(1700,1960)"><rect x="0" y="-12" width="120" height="12" fill="#2d2114"/><rect x="120" y="-12" width="120" height="12" fill="#efe2bf" stroke="#2d2114" stroke-width="2"/><rect x="0" y="-12" width="240" height="12" fill="none" stroke="#2d2114" stroke-width="2"/><text x="120" y="-22" text-anchor="middle" font-size="24" fill="#2d2114" class="lab">200 m (650 Fuss)</text></g>')

# ---- legend panel ----
LX=2080
A(f'<rect x="{LX-20}" y="30" width="{W-LX-10}" height="{H-60}" rx="14" fill="#f3e6c4" stroke="#2d2114" stroke-width="3"/>')
A(f'<text x="{LX+10}" y="100" font-size="58" font-weight="bold" fill="#2d2114">Dunmar</text>')
A(f'<text x="{LX+10}" y="140" font-size="26" font-style="italic" fill="#4a3a22">Hauptstadt von Nordgar · {"seit dem Krieg" if KRIEG else "vor dem Krieg"}</text>')
items=[(1,'Halvareth'),(2,'Der Graue Turm'),(3,'Greifenturm'),(4,'Das Siegelhaus (Kanzlei)'),(5,'Das Schwarze Haus (Vogtei)'),(6,'Der Silberschlag (Münze)'),(7,'Haupttempel und Tempelgarten'),(8,'Der Lanzenhof (Sildoras)'),(9,'Das Waaghaus (Rathaus)'),(10,'Die Pfeilerhalle'),(11,'Die Sechs Zeichen (Gilden)'),(12,'Eisenkaserne und Zeughaus'),(13,'Die Sieben Speicher'),(14,'Kontor Dhurgan'),(15,'Spital'),(16,'Die vier Räder (Mühlen)'),(17,'Badehaus'),(18,'Die Federschule'),(19,'Richtplatz, Haus des Henkers'),(20,'Militärakademie Ordaris')]
y=205
for n,s in items:
    A(f'<circle cx="{LX+28}" cy="{y-9}" r="17" fill="#1f3a5f" stroke="#fff" stroke-width="2"/><text class="num" x="{LX+28}" y="{y-2}" style="font-size:20px">{n}</text><text class="leg" x="{LX+62}" y="{y}">{s}</text>')
    y+=46
y+=16
A(f'<line x1="{LX}" y1="{y-30}" x2="{W-50}" y2="{y-30}" stroke="#2d2114" stroke-width="2"/>')
def leg(sym,s):
    global y
    A(sym.replace('YY',str(y-9))); A(f'<text class="leg" x="{LX+62}" y="{y}">{s}</text>'); y+=44
y+=14
leg(f'<line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#2d2114" stroke-width="10"/><circle cx="{LX+28}" cy="YY" r="11" fill="#8d8474" stroke="#2d2114" stroke-width="3"/>','Ringmauer mit Turm, Graben davor')
leg(f'<line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#4a3826" stroke-width="7"/>','Alte Mauer')
leg(f'<rect x="{LX+10}" y="{{}}" width="36" height="24" fill="#6b2f24" stroke="#2d2114" stroke-width="3"/>'.replace('{}','YY').replace('y="YY"','y="YY" transform="translate(0,-12)"'),'Tor oder Pforte')
leg(f'<circle cx="{LX+28}" cy="YY" r="11" fill="#a9cde3" stroke="#2d2114" stroke-width="3"/>','Gitter in der Ysra')
leg(f'<rect x="{LX+10}" y="YY" width="36" height="24" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5" transform="translate(0,-12)"/>','Wichtiges Gebäude')
leg(f'<rect x="{LX+10}" y="YY" width="36" height="24" fill="#d9c48e" stroke="#8a7650" stroke-width="2" transform="translate(0,-12)"/>','Platz')
leg(f'<rect x="{LX+10}" y="YY" width="36" height="24" rx="6" fill="#9dbb74" stroke="#5d7a3c" stroke-width="2" transform="translate(0,-12)"/>','Garten oder Wiese')
if KRIEG:
    leg(f'<rect x="{LX+18}" y="YY" width="18" height="14" fill="none" stroke="#3a3330" stroke-width="1.8" stroke-dasharray="4 3" transform="translate(0,-7)"/>','Abgebranntes Haus')
    leg(f'<path d="M{LX+17},YY l10,-16 l10,16 z" fill="#f4efe0" stroke="#4a3826" stroke-width="1.5" transform="translate(0,8)"/>','Zelt')
y+=10
A(f'<text x="{LX}" y="{y}" font-size="22" font-style="italic" fill="#4a3a22">Dachfarben zeigen die Viertel.</text>')
A(f'<text x="{LX}" y="{y+30}" font-size="22" font-style="italic" fill="#4a3a22">Entwurf, nicht massstabsgenau bis aufs Haus.</text>')
A('</svg>')
open(OUT,'w').write("\n".join(o))
