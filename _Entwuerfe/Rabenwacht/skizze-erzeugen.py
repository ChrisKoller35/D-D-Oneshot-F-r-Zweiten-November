# Erzeugt die Skizze "Rabenwacht von oben" als SVG (Norden oben, 1 px = 0,75 m).
# Aufruf: python3 -I skizze-erzeugen.py [Ausgabe.svg]
import math, random, sys
random.seed(11)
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
def plen(pl): return sum(math.hypot(pl[i+1][0]-pl[i][0],pl[i+1][1]-pl[i][1]) for i in range(len(pl)-1))

# ---------- Fluss ----------
RIV=[(-40,1612),(250,1545),(520,1470),(800,1440),(1100,1440),(1400,1410),(1700,1350),(2090,1295)]
RW=80  # halbe Breite
def yc(x):
    for i in range(len(RIV)-1):
        (x1,y1),(x2,y2)=RIV[i],RIV[i+1]
        if x1<=x<=x2: return y1+(y2-y1)*(x-x1)/(x2-x1)
    return RIV[-1][1]
def nbank(x): return yc(x)-RW
def sbank(x): return yc(x)+RW

# ---------- Stadtmauer ----------
ABENDTOR=(333,1262); PASSTOR=(1040,772); BURGTOR=(1240,1030); BRUECKENTOR=(620,1352)
WASSERPF=(955,1340); KRAEHENPF=(770,762)
LAND=[(345,1418),(336,1345),ABENDTOR,(338,1175),(345,1080),(400,930),(520,830),(680,775),KRAEHENPF,(860,750),(950,761),PASSTOR,(1100,808),(1160,840),(1228,960),BURGTOR,(1240,1180),(1230,1325)]
UFER=[(1230,1325),(1100,1338),WASSERPF,(800,1340),BRUECKENTOR,(520,1372),(345,1418)]
TOWN=LAND+UFER[1:-1]
TOWERS=[(345,1418),(336,1345),(338,1175),(345,1080),(400,930),(520,830),(680,775),(860,750),(950,761),(1100,808),(1160,840),(1228,960),(1240,1180),(1230,1325)]
UTOWERS=[(1100,1338),(800,1340),(520,1372)]
# Angerbach (Graben)
ANGER_UP=[(1560,330),(1430,470),(1300,620),(1215,790)]
MOAT=[(1215,790),(1128,772),(1052,738),(955,730),(860,720),(675,745),(505,803),(376,912),(316,1075),(303,1262),(312,1420),(300,1462)]

# ---------- Strassen ----------
PASS1=[(620,1345),(625,1300),(660,1235),(715,1165),(790,1092),(840,1047)]
PASS2=[(910,985),(940,930),(990,850),PASSTOR]
BURGG=[(910,1020),(1050,1022),(1150,1030),BURGTOR]
ABENDG=[ABENDTOR,(440,1262)]
ABENDG2=[(550,1262),(643,1266)]
UFERG=[(380,1388),(520,1350),(640,1326),(800,1318),(955,1318),(1100,1316),(1208,1302)]
streets=[(PASS1,10),(PASS2,10),(BURGG,8),(ABENDG,8),(ABENDG2,8),(UFERG,6)]
lanes=[
 [(495,1225),(500,1100),(560,960),(680,830),(765,775)],      # Kraehengasse
 [(715,1165),(600,1120),(500,1100),(350,1100)],
 [(840,1000),(700,920),(560,960)],
 [(560,960),(450,930)],
 [(1050,1022),(1085,900),(1050,810)],
 [(1050,1022),(1080,1180),(1100,1316)],
 [(955,1255),(960,1130),(935,1047)],
 [(955,1291),(955,1318)],
 [(790,1092),(800,1200),(800,1318)],
 [(1150,1030),(1160,900)],
 [(940,930),(905,840)],
 [(660,1235),(560,1180),(520,1120)],
 [(495,1297),(500,1350)],
 [(1080,1180),(1225,1180)],
]
squares={
 'Laubenmarkt':(440,1225,110,72),
 'Tempelplatz':(840,985,70,62),
 'Rossmarkt':(905,795,66,44),
 'Fischmarkt':(930,1255,50,36),
 'Rabenbrunnen':(508,988,24,24),
 'Zeughof':(1150,1094,62,40),
}
special={ # Nummer: Rechteck
 6:(445,1188,74,30), 7:(452,1303,60,28), 8:(822,925,80,54), 9:(766,1000,56,34),
 10:(1046,818,40,28), 11:(1168,1048,46,36), 12:(1000,885,58,46), 13:(590,1193,38,30),
 14:(990,1258,42,30), 18:(760,1262,40,30), 19:(418,1020,46,34),
}
gardens=[(760,930,56,48),(1110,900,40,34),(1165,960,36,30),(1105,1120,34,40)]
kohl=[(800,772,50,18),(870,766,28,18)]

TOWN_INNER=TOWN
def district(p):
    x,y=p
    if not inpoly(p,TOWN): return None
    if dist_poly(p,TOWN+[TOWN[0]])<17: return None
    if math.hypot(x-495,y-1261)<225 or (x<720 and y>1160): return 'lauben'
    if x<700+ (y-900)*0.05 and y<=1185: return 'kraehen'
    if x<720: return 'lauben'
    if y>1178: return 'ufer'
    if x>985: return 'burg'
    return 'tempel'
conf={
 'lauben':(19,(11,15),2.5,['#c98d5e','#d39a69','#bd8152']),
 'tempel':(21,(12,16),2.5,['#b9a27c','#c4ad86','#a8926e']),
 'burg':(19,(11,16),2.5,['#9aa0a8','#a9aeb5','#8a9099']),
 'ufer':(20,(10,15),3,['#7f9aa6','#8ea8b3','#728c98']),
 'kraehen':(18,(9,13),4,['#8c6f55','#997b5f','#7f644c']),
}
allst=[pl for pl,w in streets]+lanes
def in_rect(p,r,m=0):
    x,y=p; return r[0]-m<=x<=r[0]+r[2]+m and r[1]-m<=y<=r[1]+r[3]+m
def blocked(p,s):
    for pl,w in streets:
        if dist_poly(p,pl)<w/2+s/2+2: return True
    for pl in lanes:
        if dist_poly(p,pl)<2.5+s/2+1: return True
    for r in list(squares.values())+list(special.values())+gardens+kohl:
        if in_rect(p,r,s/2+3): return True
    return False
houses=[]; greens=[]
for name,(cell,(smin,smax),jit,cols) in conf.items():
    y=730
    while y<1440:
        x=320
        while x<1260:
            p=(x+random.uniform(-jit,jit)+cell/2, y+random.uniform(-jit,jit)+cell/2)
            if district(p)==name:
                w=random.uniform(smin,smax); h=random.uniform(smin,smax); s=max(w,h)
                if not blocked(p,s):
                    if name=='burg' and random.random()<0.16:
                        greens.append((p[0],p[1],w+5,h+5))
                    else:
                        rot=random.uniform(0,90) if name=='kraehen' else nearest_angle(p,allst)+random.uniform(-8,8)
                        houses.append((name,p[0],p[1],w,h,rot,random.choice(cols)))
            x+=cell
        y+=cell
counts={}
for h in houses: counts[h[0]]=counts.get(h[0],0)+1
print('Haeuser in der Mauer:',counts,sum(counts.values()))
print('Stadtmauer m:',round(plen(LAND)*0.75),'Ufermauer m:',round(plen(UFER)*0.75))

# ---------- Burgberg ----------
HILL=[(1420,770),(1470,650),(1580,575),(1720,560),(1850,620),(1915,730),(1905,860),(1830,960),(1700,1010),(1560,1000),(1460,930)]
ROCK=[(1535,745),(1570,675),(1650,640),(1745,655),(1800,720),(1805,830),(1760,905),(1670,930),(1580,905),(1540,840)]
BURGWEG=[BURGTOR,(1300,1036),(1380,1005),(1452,940),(1510,915),(1570,925),(1590,890),(1540,850),(1490,820),(1500,780),(1545,772),(1594,780)]
STIEGE=[(1258,1018),(1350,950),(1440,880),(1520,820),(1590,776)]
REITWEG=[(1560,770),(1520,690),(1470,600),(1400,515),(1300,440),(1198,400)]
PASSSTR=[PASSTOR,(1075,738),(1130,640),(1175,520),(1195,380),(1200,200),(1215,-20)]
DUNMAR=[(640,1556),(645,1640),(610,1790),(520,1900),(430,2010)]
WEST=[ABENDTOR,(300,1262),(200,1252),(80,1222),(-10,1215)]
BRIDGE=[(620,1356),(640,1552)]
STEG=[(955,1346),(962,1440),(985,1532)]
STEGWEG=[(985,1532),(975,1580),(900,1640),(780,1668),(645,1672)]
print('Burgweg m:',round(plen(BURGWEG)*0.75),'Bruecke m:',round(plen(BRIDGE)*0.75))

# ---------- Vorstaedte ----------
def scatter(poly_or_fn,bbox,cell,size,cols,avoid=[],rotfn=None,jit=3,keep=1.0):
    out=[]
    x0,y0,x1,y1=bbox
    y=y0
    while y<y1:
        x=x0
        while x<x1:
            p=(x+random.uniform(-jit,jit),y+random.uniform(-jit,jit))
            ok=poly_or_fn(p) if callable(poly_or_fn) else inpoly(p,poly_or_fn)
            if ok and random.random()<keep and all(dist_poly(p,pl)>d for pl,d in avoid):
                w=random.uniform(*size); h=random.uniform(*size)
                rot=rotfn(p) if rotfn else random.uniform(-20,20)
                out.append((p[0],p[1],w,h,rot,random.choice(cols)))
            x+=cell
        y+=cell
    return out
QUAY_X0,QUAY_X1=300,598
def ueber(p):
    x,y=p
    if not (230<x<1060): return False
    top=sbank(x)+(84 if QUAY_X0-20<x<QUAY_X1+34 else 26)
    depth=250-abs(x-640)*0.42
    if math.hypot(x-676,y-1574)<24: return False
    if math.hypot(x-985,y-1546)<22: return False
    return top<y<top+max(depth,40)
sub=[]
sub+= [('ueber',)+h for h in scatter(ueber,(230,1540,1060,1900),22,(12,17),['#b79a72','#c2a57c','#a98d66'],avoid=[(DUNMAR,16),(STEGWEG,10)],rotfn=lambda p: math.degrees(math.atan2(-75,270)) if p[0]<700 else random.uniform(-12,12),keep=0.76)]
def fischerau(p):
    x,y=p; return 1262<x<1500 and nbank(x)-84<y<nbank(x)-16
sub+= [('fisch',)+h for h in scatter(fischerau,(1262,1230,1500,1340),17,(9,13),['#7f9aa6','#8ea8b3'],keep=0.85)]
def lohgrund(p):
    x,y=p; return 95<x<282 and 1300<y<nbank(x)-18
sub+= [('loh',)+h for h in scatter(lohgrund,(95,1300,282,1480),22,(11,16),['#8c6f55','#997b5f'],keep=0.8)]
def passvor(p):
    d=dist_poly(p,[(1085,728),(1130,640),(1175,520),(1192,410)])
    return 12<d<62 and not inpoly(p,TOWN) and dist_poly(p,MOAT)>22 and dist_poly(p,ANGER_UP)>16 and dist_poly(p,LAND)>40
sub+= [('pass',)+h for h in scatter(passvor,(1030,400,1270,760),21,(12,17),['#b9a27c','#c4ad86'],rotfn=lambda p:-68+random.uniform(-10,10),keep=0.9)]
def burgweg(p):
    d=dist_poly(p,[(1262,1034),(1300,1036),(1380,1005),(1440,950)])
    return 11<d<40
sub+= [('weg',)+h for h in scatter(burgweg,(1255,930,1450,1080),24,(11,15),['#9aa0a8','#a9aeb5'],keep=0.55)]
cs={}
for h in sub: cs[h[0]]=cs.get(h[0],0)+1
print('Vorstaedte:',cs)

# ---------- SVG ----------
o=[]; A=o.append
A(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Liberation Serif, DejaVu Serif, serif">')
A('''<defs>
<filter id="paper" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="4" seed="5"/><feColorMatrix values="0 0 0 0 0.45  0 0 0 0 0.33  0 0 0 0 0.15  0 0 0 0.22 0"/></filter>
<pattern id="grass" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M5 9 l2 -5 l2 5 M17 21 l2 -5 l2 5" stroke="#8a9a5b" stroke-width="1.1" fill="none" opacity=".5"/></pattern>
<pattern id="field" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(18)"><path d="M0 7 h14" stroke="#b39a52" stroke-width="1.4" opacity=".6"/></pattern>
<pattern id="field2" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(-62)"><path d="M0 7 h14" stroke="#b39a52" stroke-width="1.4" opacity=".6"/></pattern>
<pattern id="wave" width="60" height="30" patternUnits="userSpaceOnUse"><path d="M6 15 q7 -7 14 0 t14 0" stroke="#3f7396" stroke-width="1.4" fill="none" opacity=".45"/></pattern>
<clipPath id="mapclip"><rect x="0" y="0" width="2050" height="2000"/></clipPath>
<style>
.lab{paint-order:stroke;stroke:#f3e6c4;stroke-width:7px;stroke-linejoin:round;fill:#2d2114}
.dist{font-size:31px;font-style:italic;font-weight:bold;letter-spacing:3px;text-anchor:middle}
.sq{font-size:20px;font-weight:bold;text-anchor:middle}
.gate{font-size:23px;font-weight:bold}
.sm{font-size:18px;font-style:italic}
.out{font-size:27px;font-style:italic;fill:#3d3320;text-anchor:middle;paint-order:stroke;stroke:#e6ddb0;stroke-width:6px;stroke-linejoin:round}
.riv{font-size:44px;font-style:italic;fill:#1f4f73;letter-spacing:10px;text-anchor:middle;paint-order:stroke;stroke:#bcd9ea;stroke-width:5px}
.num{font-size:19px;font-weight:bold;fill:#fff;text-anchor:middle;font-family:Liberation Sans, DejaVu Sans, sans-serif}
.leg{font-size:25px;fill:#2d2114}
</style></defs>''')
A(f'<rect width="{W}" height="{H}" fill="#ead9ae"/>')
A('<g clip-path="url(#mapclip)">')
A(f'<rect width="{MAPW}" height="{H}" fill="#c3cc93" opacity=".6"/>')
A(f'<rect width="{MAPW}" height="{H}" fill="url(#grass)"/>')
# Felder
fields=[((60,120,300,190),'field'),((420,80,330,170),'field2'),((120,360,250,200),'field2'),((900,110,235,190),'field'),((1640,80,330,190),'field2'),
        ((30,1800,230,170),'field'),((820,1860,330,130),'field2'),((1220,1560,330,200),'field'),((1600,1640,360,230),'field2'),((1250,1820,300,160),'field2'),((1790,1040,230,150),'field')]
for (x,y,w,h),pat in fields:
    A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#dccf8d" opacity=".75"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="url(#{pat})" stroke="#9a8a52" stroke-width="1.5" stroke-dasharray="6 5"/>')
# Baeume
def tree(x,y,r=9): A(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#7f9a55" stroke="#4f6a35" stroke-width="1.3"/>')
for cx,cy,n,sp in [(1900,1500,46,150),(180,900,22,100),(1950,900,20,90),(330,1940,12,55),(1480,300,14,70)]:
    for i in range(n):
        tree(cx+random.gauss(0,sp*0.5),cy+random.gauss(0,sp*0.4),random.uniform(8,13))
# Burgberg
A(f'<path d="{smooth(HILL+[HILL[0]])}" fill="#b4bf82" stroke="#7d8a52" stroke-width="2"/>')
for i in range(len(HILL)):
    x1,y1=HILL[i]; x2,y2=HILL[(i+1)%len(HILL)]
    for t in (0.15,0.4,0.65,0.9):
        x=x1+(x2-x1)*t; y=y1+(y2-y1)*t; dx,dy=1670-x,790-y; L=math.hypot(dx,dy)
        A(f'<line x1="{x+dx/L*8:.0f}" y1="{y+dy/L*8:.0f}" x2="{x+dx/L*34:.0f}" y2="{y+dy/L*34:.0f}" stroke="#7d8a52" stroke-width="1.5"/>')
# Obsthang
for i in range(46):
    x=random.uniform(1300,1500); y=random.uniform(1050,1210)
    if inpoly((x,y),HILL) or (x-1300)*0.5+1040<y<1215 and dist_poly((x,y),BURGWEG)>24 and y<nbank(x)-100:
        tree(x,y,7)
A(f'<path d="{path(ROCK,True)}" fill="#a79f90" stroke="#5a4c3a" stroke-width="3" stroke-linejoin="round"/>')
for i in range(len(ROCK)):
    x1,y1=ROCK[i]; x2,y2=ROCK[(i+1)%len(ROCK)]
    for t in (0.25,0.5,0.75):
        x=x1+(x2-x1)*t; y=y1+(y2-y1)*t; dx,dy=1670-x,785-y; L=math.hypot(dx,dy)
        A(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x+dx/L*20:.0f}" y2="{y+dy/L*20:.0f}" stroke="#5a4c3a" stroke-width="1.6"/>')
# Abendhuegel
AH=[(60,1060),(120,1010),(200,1020),(240,1080),(215,1150),(130,1170),(65,1130)]
A(f'<path d="{smooth(AH+[AH[0]])}" fill="#b4bf82" stroke="#7d8a52" stroke-width="2"/>')
for i in range(len(AH)):
    x1,y1=AH[i]; x2,y2=AH[(i+1)%len(AH)]
    for t in (0.3,0.7):
        x=x1+(x2-x1)*t; y=y1+(y2-y1)*t; dx,dy=150-x,1090-y; L=math.hypot(dx,dy)
        A(f'<line x1="{x+dx/L*6:.0f}" y1="{y+dy/L*6:.0f}" x2="{x+dx/L*24:.0f}" y2="{y+dy/L*24:.0f}" stroke="#7d8a52" stroke-width="1.5"/>')
# Fluss
A(f'<path d="{smooth(RIV)}" stroke="#4f86ab" stroke-width="{2*RW+8}" fill="none"/>')
A(f'<path d="{smooth(RIV)}" stroke="#9cc5de" stroke-width="{2*RW}" fill="none"/>')
A(f'<path d="{smooth(RIV)}" stroke="url(#wave)" stroke-width="{2*RW-10}" fill="none"/>')
# Angerbach
for pl in (ANGER_UP,MOAT):
    A(f'<path d="{smooth(pl)}" stroke="#4f86ab" stroke-width="12" fill="none" stroke-linecap="round"/>')
    A(f'<path d="{smooth(pl)}" stroke="#9cc5de" stroke-width="7" fill="none" stroke-linecap="round"/>')
# Strassen aussen
def road(pl,w,dash=None):
    d=f' stroke-dasharray="{dash}"' if dash else ''
    A(f'<path d="{smooth(pl)}" stroke="#8a7650" stroke-width="{w+3}" fill="none" stroke-linecap="round"{d}/>' if not dash else '')
    A(f'<path d="{smooth(pl)}" stroke="#d8c38f" stroke-width="{w}" fill="none" stroke-linecap="round"{d}/>')
road(PASSSTR,18); road(DUNMAR,18); road(WEST,14); road(BURGWEG,11); road(REITWEG,6)
A(f'<path d="{smooth(STIEGE)}" stroke="#5a4c3a" stroke-width="4" fill="none" stroke-dasharray="3 6"/>')
road([KRAEHENPF,(765,735),(740,700)],5); road(STEGWEG,5)
road([(140,1175),(160,1230),(200,1252)],5); road([(215,1040),(232,1010)],4)
# Rabenanger, Friedhof, Netzwiese
A('<rect x="480" y="480" width="400" height="200" rx="18" fill="#b7cc8a" stroke="#6f8648" stroke-width="2.5" stroke-dasharray="10 6"/>')
for i,(x,y) in enumerate([(470,470),(520,462),(880,476),(892,540),(886,690),(480,690)]): tree(x,y,13)
A('<rect x="215" y="690" width="120" height="92" rx="8" fill="#c7cf9e" stroke="#6b5636" stroke-width="2"/>')
for i in range(28):
    x=228+(i%7)*16; y=702+(i//7)*20
    A(f'<path d="M{x},{y} v10 M{x-4},{y+3} h8" stroke="#4a3826" stroke-width="1.6"/>')
A('<rect x="1512" y="1232" width="92" height="50" rx="10" fill="#b7cc8a" stroke="#6f8648" stroke-width="2"/>')
# Stadtboden
A(f'<path d="{path(TOWN,True)}" fill="#efe2bf"/>')
for (x,y,w,h) in gardens: A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#9dbb74" stroke="#5d7a3c" stroke-width="2"/>')
for (x,y,w,h) in kohl: A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#a8c07e" stroke="#6f8648" stroke-width="1.3" transform="rotate(-4 {x} {y})"/>')
for (x,y,w,h) in greens: A(f'<rect x="{x-w/2:.1f}" y="{y-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="5" fill="#a8c07e" stroke="#6f8648" stroke-width="1"/>')
for pl in lanes: A(f'<path d="{smooth(pl)}" stroke="#d8c38f" stroke-width="5" fill="none" stroke-linecap="round"/>')
for pl,w in streets: A(f'<path d="{smooth(pl)}" stroke="#cdb57c" stroke-width="{w}" fill="none" stroke-linecap="round"/>')
for n,(x,y,w,h) in squares.items():
    dash=' stroke-dasharray="5 4"' if n=='Zeughof' else ''
    A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#d9c48e" stroke="#8a7650" stroke-width="2"{dash}/>')
A('<circle cx="520" cy="1000" r="5" fill="#9cc5de" stroke="#2d2114" stroke-width="1.5"/>')
# Haeuser
def house(x,y,w,h,rot,col):
    A(f'<rect x="{x-w/2:.1f}" y="{y-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{col}" stroke="#4a3826" stroke-width="1" transform="rotate({rot:.0f} {x:.1f} {y:.1f})"/>')
for (name,x,y,w,h,rot,col) in houses: house(x,y,w,h,rot,col)
for (name,x,y,w,h,rot,col) in sub: house(x,y,w,h,rot,col)
# besondere Gebaeude
for n,(x,y,w,h) in special.items():
    A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5"/>')
A('<circle cx="893" cy="952" r="9" fill="#5f5a52" stroke="#2d2114" stroke-width="2.5"/>')  # Spitzturm
# Laende, Kraene, Speicher, Werft
qa=(QUAY_X0,sbank(QUAY_X0)); qb=(QUAY_X1,sbank(QUAY_X1))
ang=math.degrees(math.atan2(qb[1]-qa[1],qb[0]-qa[0]))
A(f'<g transform="translate({qa[0]:.0f},{qa[1]:.0f}) rotate({ang:.1f})">')
A(f'<rect x="0" y="-10" width="{math.hypot(qb[0]-qa[0],qb[1]-qa[1]):.0f}" height="34" fill="#d9c48e" stroke="#8a7650" stroke-width="2"/>')
for i in range(5):
    A(f'<rect x="{26+i*58}" y="-44" width="12" height="36" fill="#8d6a4a" stroke="#2d2114" stroke-width="1.5"/>')
for i in range(6):
    A(f'<rect x="{6+i*50}" y="30" width="40" height="26" fill="#7a3b2e" stroke="#2d2114" stroke-width="2"/>')
for x in (95,215):
    A(f'<circle cx="{x}" cy="6" r="9" fill="#8d6a4a" stroke="#2d2114" stroke-width="2"/><line x1="{x}" y1="6" x2="{x+4}" y2="-30" stroke="#2d2114" stroke-width="3"/>')
def kahn(x,y,rot=0,l=40,col='#a07a50'):
    A(f'<path d="M{x-l/2},{y} q{l/2},-9 {l},0 q-{l/2},9 -{l},0 Z" fill="{col}" stroke="#2d2114" stroke-width="1.5" transform="rotate({rot} {x} {y})"/>')
for x,y in [(60,-56),(150,-60),(245,-56),(110,-78),(200,-80)]: kahn(x,y,0,46)
A('</g>')
# Werft
wx=232; wy=sbank(wx)+22
A(f'<g transform="translate({wx},{wy:.0f}) rotate({ang:.1f})"><rect x="-44" y="-8" width="70" height="40" fill="#c9b07a" stroke="#8a7650" stroke-width="2" stroke-dasharray="5 4"/><path d="M-36,10 q26,-14 52,0 q-26,14 -52,0 Z" fill="none" stroke="#2d2114" stroke-width="2"/><rect x="-40" y="36" width="42" height="22" fill="#7a3b2e" stroke="#2d2114" stroke-width="2"/></g>')
# Kaehne im Fluss, Fischerboote
for x,dy,r in [(180,22,-14),(330,8,-14)]: kahn(x,yc(x)+dy,r,44)
for x,dy,r in [(1130,28,-3),(1500,-12,-10),(1790,20,-9),(860,40,0)]: kahn(x,yc(x)+dy,r,24,'#c9b07a')
for x in (1290,1330,1380,1430,1470): kahn(x,nbank(x)+8,-8,22,'#c9b07a')
for x in (700,1090,1140,1190): kahn(x,nbank(x)+6,-2,20,'#c9b07a')
# Faehre
fx=1560
A(f'<line x1="{fx}" y1="{nbank(fx):.0f}" x2="{fx+14}" y2="{sbank(fx+14):.0f}" stroke="#2d2114" stroke-width="2" stroke-dasharray="7 6"/>')
A(f'<rect x="{fx-2}" y="{yc(fx)-10:.0f}" width="22" height="16" fill="#c9b07a" stroke="#2d2114" stroke-width="1.6"/>')
# Schiffsmuehlen
MILLS=[(735,0),(805,0),(875,0)]
MILLS=[(x,nbank(x)+26) for x,_ in MILLS]
for x,y in MILLS:
    A(f'<rect x="{x-13}" y="{y-9:.0f}" width="26" height="18" fill="#7a3b2e" stroke="#2d2114" stroke-width="2"/><circle cx="{x}" cy="{y+17:.0f}" r="7" fill="none" stroke="#2d2114" stroke-width="2.5"/><line x1="{x}" y1="{y-9:.0f}" x2="{x}" y2="{nbank(x):.0f}" stroke="#2d2114" stroke-width="1.5"/>')
# Saegemuehle Lohgrund
sx=268; sy=nbank(sx)-6
A(f'<rect x="{sx-14}" y="{sy-22:.0f}" width="30" height="20" fill="#7a3b2e" stroke="#2d2114" stroke-width="2"/><circle cx="{sx+22}" cy="{sy-10:.0f}" r="7" fill="none" stroke="#2d2114" stroke-width="2.5"/>')
for i in range(4):
    x=120+i*30; A(f'<rect x="{x}" y="{nbank(x)+4:.0f}" width="24" height="14" fill="#b08a58" stroke="#2d2114" stroke-width="1.3" transform="rotate(-14 {x} {nbank(x):.0f})"/>')
# Bruecke
bx1,by1=BRIDGE[0]; bx2,by2=BRIDGE[1]
A(f'<line x1="{bx1}" y1="{by1}" x2="{bx2}" y2="{by2}" stroke="#2d2114" stroke-width="27"/>')
A(f'<line x1="{bx1}" y1="{by1}" x2="{bx2}" y2="{by2}" stroke="#d9ccb0" stroke-width="20"/>')
for i in range(1,5):
    t=0.1+i*0.16+0.0
    x=bx1+(bx2-bx1)*t; y=by1+(by2-by1)*t
    A(f'<rect x="{x-22:.0f}" y="{y-5:.0f}" width="44" height="10" fill="#8d8474" stroke="#2d2114" stroke-width="2" transform="rotate(6 {x:.0f} {y:.0f})"/>')
A(f'<line x1="{bx1}" y1="{by1}" x2="{bx2}" y2="{by2}" stroke="#d9ccb0" stroke-width="19"/>')
tm=0.5; mx=bx1+(bx2-bx1)*tm; my=by1+(by2-by1)*tm
A(f'<rect x="{mx-9:.0f}" y="{my-14:.0f}" width="18" height="28" fill="#b08a58" stroke="#2d2114" stroke-width="1.2" transform="rotate(-6 {mx:.0f} {my:.0f})"/>')
# Zollturm
A(f'<rect x="{bx2-18}" y="{by2-6}" width="36" height="32" fill="#5f5a52" stroke="#2d2114" stroke-width="3"/>')
# Fischersteg (gedeckter Holzsteg)
for i in range(len(STEG)-1):
    (x1,y1),(x2,y2)=STEG[i],STEG[i+1]
    n=5
    for k in range(1,n):
        x=x1+(x2-x1)*k/n; y=y1+(y2-y1)*k/n
        A(f'<rect x="{x-9:.0f}" y="{y-3:.0f}" width="18" height="6" fill="#5a4c3a" stroke="#2d2114" stroke-width="1"/>')
A(f'<path d="{path(STEG)}" stroke="#2d2114" stroke-width="11" fill="none" stroke-linejoin="round"/>')
A(f'<path d="{path(STEG)}" stroke="#a3683f" stroke-width="7" fill="none" stroke-linejoin="round"/>')
A(f'<path d="{path(STEG)}" stroke="#5a3420" stroke-width="1.5" fill="none" stroke-linejoin="round"/>')
A(f'<rect x="{STEG[-1][0]-9}" y="{STEG[-1][1]-4}" width="18" height="16" fill="#7a3b2e" stroke="#2d2114" stroke-width="2"/>')
# Wegturm + Schenke
A('<rect x="1440" y="926" width="24" height="24" fill="#5f5a52" stroke="#2d2114" stroke-width="3"/>')
A('<rect x="1470" y="934" width="22" height="16" fill="#7a3b2e" stroke="#2d2114" stroke-width="2"/>')
# Burg
A('<g>')
A('<rect x="1604" y="704" width="96" height="152" fill="#d9ccb0" stroke="#2d2114" stroke-width="6" stroke-linejoin="round"/>')
A('<rect x="1698" y="762" width="20" height="36" fill="#d9ccb0" stroke="#2d2114" stroke-width="5"/>')          # Kommandotrakt Ost
A('<rect x="1628" y="752" width="62" height="56" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5"/>')        # Saalbau
A('<rect x="1612" y="712" width="80" height="14" fill="#8f97a3" stroke="#2d2114" stroke-width="1.8"/>')        # Kasernen Nord
A('<rect x="1612" y="834" width="80" height="14" fill="#8f97a3" stroke="#2d2114" stroke-width="1.8"/>')        # Stall/Horst Sued
A('<rect x="1630" y="730" width="50" height="18" fill="#e6d8b0" stroke="#8a7650" stroke-width="1.3"/>')        # Uebungshof
A('<rect x="1630" y="812" width="50" height="18" fill="#e6d8b0" stroke="#8a7650" stroke-width="1.3"/>')        # Wirtschaftshof
A('<rect x="1686" y="850" width="26" height="18" fill="#b08a58" stroke="#2d2114" stroke-width="2"/>')          # Landeterrasse
for (x,y) in [(1604,704),(1700,704),(1604,856),(1700,856)]:
    A(f'<rect x="{x-9}" y="{y-9}" width="18" height="18" fill="#8d8474" stroke="#2d2114" stroke-width="2.5"/>')
for y in (766,794): A(f'<circle cx="1602" cy="{y}" r="10" fill="#8d8474" stroke="#2d2114" stroke-width="2.5"/>')
A('<rect x="1596" y="774" width="12" height="12" fill="#6b2f24" stroke="#2d2114" stroke-width="2"/>')
A('<circle cx="1616" cy="780" r="4" fill="#9cc5de" stroke="#2d2114" stroke-width="1.3"/>')
A('</g>')
# Mauern
A(f'<path d="{path(UFER)}" fill="none" stroke="#4a3826" stroke-width="6" stroke-linejoin="round"/>')
A(f'<path d="{path(LAND)}" fill="none" stroke="#2d2114" stroke-width="10" stroke-linejoin="round"/>')
for (x,y) in TOWERS: A(f'<circle cx="{x}" cy="{y}" r="12" fill="#8d8474" stroke="#2d2114" stroke-width="3"/>')
for (x,y) in UTOWERS: A(f'<rect x="{x-8}" y="{y-8}" width="16" height="16" fill="#8d8474" stroke="#2d2114" stroke-width="2.5"/>')
def gate(p,b,big=True):
    x,y=p; s=20 if big else 12
    A(f'<rect x="{x-s:.1f}" y="{y-s*0.7:.1f}" width="{2*s}" height="{s*1.4:.1f}" fill="#6b2f24" stroke="#2d2114" stroke-width="3" transform="rotate({b} {x:.1f} {y:.1f})"/>')
gate(ABENDTOR,90); gate(PASSTOR,32); gate(BURGTOR,90); gate(BRUECKENTOR,-8)
gate(WASSERPF,0,False); gate(KRAEHENPF,-8,False)
for dx,dy in ((-22,-15),(24,14)):
    A(f'<circle cx="{PASSTOR[0]+dx}" cy="{PASSTOR[1]+dy}" r="11" fill="#8d8474" stroke="#2d2114" stroke-width="3"/><path d="M{PASSTOR[0]+dx-5},{PASSTOR[1]+dy} h10 M{PASSTOR[0]+dx},{PASSTOR[1]+dy-5} v10" stroke="#fff" stroke-width="2.5"/>')
# Richtplatz
A('<circle cx="240" cy="996" r="14" fill="#efe2bf" stroke="#2d2114" stroke-width="3"/><path d="M240,986 v20 M232,992 h16" stroke="#2d2114" stroke-width="3"/>')
# Namen in zwei Gruppen: NAMEN lässt sich ausblenden, BLEIBT (Viertel, Vorstädte, Burg) bleibt immer stehen
NAMEN=[]; BLEIBT=[]
# Blickpunkt des Bildes
NAMEN.append('<g transform="translate(150,1088)"><circle r="9" fill="#8a2d21" stroke="#fff" stroke-width="2"/><path d="M12,0 L74,-20 M12,0 L74,22" stroke="#8a2d21" stroke-width="2.5" stroke-dasharray="6 5" fill="none"/></g>')
# Fliessrichtung
for x in (1250,1640,420):
    y=yc(x)+ (38 if x!=420 else -30)
    A(f'<path d="M{x+26},{y-6:.0f} L{x-26},{y+2:.0f} m12,-9 l-12,9 l13,7" stroke="#1f4f73" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')

# ---- Nummern ----
def badge(n,x,y):
    NAMEN.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="15" fill="#1f3a5f" stroke="#fff" stroke-width="2"/><text class="num" x="{x:.0f}" y="{y+6.5:.0f}">{n}</text>')
badges={1:(1659,780),2:(1452,902),3:(588,1338),4:(664,1452),5:(676,1574),6:(482,1203),7:(482,1317),8:(852,952),9:(794,1017),
        10:(1066,832),11:(1191,1066),12:(1029,908),13:(609,1208),14:(1011,1273),16:(196,1668),18:(780,1277),19:(441,1037),20:(992,1432)}
for n,(x,y) in badges.items(): badge(n,x,y)
badge(15,qa[0]+150*math.cos(math.radians(ang))-50*math.sin(math.radians(ang))+0, qa[1]+150*math.sin(math.radians(ang))+78*math.cos(math.radians(ang)))
badge(17,MILLS[1][0],MILLS[1][1]+40)

# ---- Beschriftung ----
def T(cls,x,y,s,rot=None,anchor=None,style=None):
    tr=f' transform="rotate({rot} {x} {y})"' if rot is not None else ''
    an=f' text-anchor="{anchor}"' if anchor else ''
    st=f' style="{style}"' if style else ''
    (BLEIBT if cls=='dist' else NAMEN).append(f'<text class="lab {cls}" x="{x}" y="{y}"{tr}{an}{st}>{s}</text>')
T('dist',505,1150,'LAUBENVIERTEL',style='font-size:27px')
T('dist',560,890,'KRÄHENNEST')
T('dist',842,878,'TEMPELVIERTEL',style='font-size:26px')
T('dist',1125,985,'BURGHALDE',style='font-size:27px')
T('dist',1122,1236,'UFERVIERTEL',style='font-size:25px')
T('sq',495,1268,'Laubenmarkt')
T('sq',875,1072,'Tempelplatz')
T('sq',938,788,'Rossmarkt')
T('sm',955,1247,'Fischmarkt',anchor='middle')
T('sm',548,1000,'Rabenbrunnen')
T('sm',1181,1152,'Zeughof',anchor='middle')
T('sm',742,1126,'Passstrasse',rot=-44,anchor='middle')
T('sm',1100,1012,'Burggasse',anchor='middle',style='font-size:16px')
T('gate',318,1235,'Abendtor',anchor='end')
T('gate',1000,715,'Passtor',anchor='end')
T('gate',1262,1075,'Burgtor')
T('gate',560,1412,'Brückentor',anchor='end')
T('sm',940,1378,'Wasserpforte',anchor='end')
T('sm',1004,1478,'Fischersteg')
T('sm',770,742,'Krähenpforte',anchor='middle')
T('sm',720,1500,'Rabenbrücke')
T('sm',1385,1075,'Burgweg',rot=-22,anchor='middle')
T('sm',1385,905,'Rabenstiege',rot=-36,anchor='middle')
T('sm',1462,640,'Reitweg',rot=58,anchor='middle')
T('sm',1392,556,'Angerbach',rot=-49,anchor='middle')
T('sm',1590,1452,'Fähre')
def O(x,y,s,size=None,anchor=None,bleibt=False):
    st=f' style="font-size:{size}px"' if size else ''
    if anchor: st=f' style="font-size:{size or 27}px;text-anchor:{anchor}"'
    (BLEIBT if bleibt else NAMEN).append(f'<text class="out" x="{x}" y="{y}"{st}>{s}</text>')
O(1668,985,'RABENFELS',30)
O(1668,628,'Burg Rabenwacht',26,bleibt=True)
O(680,585,'Rabenanger')
O(680,618,'Festwiese, Viehmarkt, Übungsplatz',20)
O(275,672,'Rabenacker',24)
O(275,806,'(Friedhof)',20)
O(1345,480,'Passvorstadt',bleibt=True)
O(1238,46,'↑ zum Felsenpass',24,'start')
O(1395,1185,'Obsthang',22)
O(1380,1225,'Fischerau',bleibt=True)
O(1558,1222,'Netzwiese',20)
O(690,1740,'ÜBERWASSER',34,bleibt=True)
O(505,1978,'↙ nach Dunmar (Landstrasse)',22,'start')
O(185,1290,'Lohgrund',bleibt=True)
O(150,998,'Abendhügel',24)
O(150,1065,'Blick des Bildes',17)
O(262,1002,'Richtplatz',19,'start')
O(14,1205,'← Uferstrasse nach Vellamar',20,'start')
O(2040,1226,'flussaufwärts: Sturmklamm, Sturmgebiet →',20,'end')
NAMEN.append(f'<text x="18" y="1562" transform="rotate(-14 18 1562)" style="font-size:21px;font-style:italic;fill:#1f4f73;paint-order:stroke;stroke:#bcd9ea;stroke-width:4px">← flussabwärts: Vellamar, Dunmar</text>')
NAMEN.append(f'<text class="riv" x="1850" y="{yc(1850)+16:.0f}" transform="rotate(-9 1850 {yc(1850):.0f})">GRAUACH</text>')
NAMEN.append(f'<text class="lab sm" x="1090" y="752" style="font-size:16px">+ = Ballisten</text>')
i_n0=len(o); A('<g class="namen">'); o.extend(NAMEN); A('</g>'); i_n1=len(o)
A('<g class="bleibt">'); o.extend(BLEIBT); A('</g>')
# Kompass
A('<g transform="translate(1950,150)"><circle r="62" fill="#efe2bf" stroke="#2d2114" stroke-width="3"/><path d="M0,-52 L13,0 L0,52 L-13,0 Z" fill="#2d2114"/><path d="M0,-52 L13,0 L-13,0 Z" fill="#8a2d21"/><text y="-70" text-anchor="middle" font-size="34" font-weight="bold" fill="#2d2114">N</text></g>')
# Massstab: 1 px = 0,75 m -> 200 m = 267 px
A('<g transform="translate(1730,1960)"><rect x="0" y="-12" width="133" height="12" fill="#2d2114"/><rect x="133" y="-12" width="134" height="12" fill="#efe2bf" stroke="#2d2114" stroke-width="2"/><rect x="0" y="-12" width="267" height="12" fill="none" stroke="#2d2114" stroke-width="2"/><text x="133" y="-22" text-anchor="middle" font-size="24" class="lab">200 m (650 Fuss)</text></g>')
A('</g>')
i_p=len(o); A(f'<rect width="{W}" height="{H}" class="papier" filter="url(#paper)"/>')  # Attribut-Reihenfolge so lassen: die Gesamtkarte entfernt dieses Rechteck per Muster
# ---- Legende ----
LX=2090
i_l0=len(o); A('<g class="legende">')
A(f'<rect x="{LX-20}" y="30" width="{W-LX-10}" height="{H-60}" rx="14" fill="#f3e6c4" stroke="#2d2114" stroke-width="3"/>')
A(f'<text x="{LX+10}" y="98" font-size="56" font-weight="bold" fill="#2d2114">Rabenwacht</text>')
A(f'<text x="{LX+10}" y="136" font-size="24" font-style="italic" fill="#4a3a22">Burg und Stadt vor dem Krieg · Skizze von oben</text>')
items=[(1,'Burg Rabenwacht'),(2,'Wegturm, Schenke «Der Halbe Weg»'),(3,'Brückentor mit Zollstube'),(4,'Rabenbrücke'),(5,'Zollturm'),(6,'Rathaus'),(7,'Waaghaus'),(8,'Tempel mit Spitzturm, Tempelgarten'),(9,'Tempelspital'),(10,'Passamt'),(11,'Wachhaus und Zeughaus'),(12,'Veldarer Hof'),(13,'Hammerhof (Dhurgan)'),(14,'Gildenhaus der Schiffer'),(15,'Die Lände: Kräne und Speicher'),(16,'Werft Langruder'),(17,'Die drei Schiffsmühlen'),(18,'Badehaus «Zum Zuber»'),(19,'Brauerei Rabenbräu'),(20,'Fischersteg (gedeckter Holzsteg)')]
y=198
for n,s in items:
    A(f'<circle cx="{LX+28}" cy="{y-9}" r="17" fill="#1f3a5f" stroke="#fff" stroke-width="2"/><text class="num" x="{LX+28}" y="{y-2}" style="font-size:20px">{n}</text><text class="leg" x="{LX+62}" y="{y}">{s}</text>')
    y+=45
y+=14
A(f'<line x1="{LX}" y1="{y-30}" x2="{W-50}" y2="{y-30}" stroke="#2d2114" stroke-width="2"/>')
def leg(sym,s):
    global y
    A(sym.replace('YY',str(y-9))); A(f'<text class="leg" x="{LX+62}" y="{y}">{s}</text>'); y+=43
y+=12
leg(f'<line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#2d2114" stroke-width="10"/><circle cx="{LX+28}" cy="YY" r="11" fill="#8d8474" stroke="#2d2114" stroke-width="3"/>','Stadtmauer mit Turm')
leg(f'<line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#4a3826" stroke-width="6"/>','Ufermauer')
leg(f'<rect x="{LX+10}" y="YY" width="36" height="24" fill="#6b2f24" stroke="#2d2114" stroke-width="3" transform="translate(0,-12)"/>','Tor oder Pforte')
leg(f'<line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#4f86ab" stroke-width="12"/><line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#9cc5de" stroke-width="7"/>','Angerbach (Graben)')
leg(f'<rect x="{LX+10}" y="YY" width="36" height="24" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5" transform="translate(0,-12)"/>','Wichtiges Gebäude')
leg(f'<rect x="{LX+10}" y="YY" width="36" height="24" fill="#d9c48e" stroke="#8a7650" stroke-width="2" transform="translate(0,-12)"/>','Platz')
leg(f'<rect x="{LX+10}" y="YY" width="36" height="24" rx="6" fill="#9dbb74" stroke="#5d7a3c" stroke-width="2" transform="translate(0,-12)"/>','Garten oder Wiese')
leg(f'<line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#5a4c3a" stroke-width="4" stroke-dasharray="3 6"/>','Treppe (Rabenstiege)')
leg(f'<path d="M{LX+8},YY q20,-9 40,0 q-20,9 -40,0 Z" fill="#a07a50" stroke="#2d2114" stroke-width="1.5"/>','Lastkahn, Boot')
leg(f'<circle cx="{LX+28}" cy="YY" r="9" fill="#8a2d21" stroke="#fff" stroke-width="2"/>','Standort des Bildes «Abend …»')
y+=8
A(f'<text x="{LX}" y="{y}" font-size="21" font-style="italic" fill="#4a3a22">Dachfarben zeigen die Viertel.</text>')
A(f'<text x="{LX}" y="{y+28}" font-size="21" font-style="italic" fill="#4a3a22">Entwurf, nicht massstabsgenau bis aufs Haus.</text>')
A('</g>'); i_l1=len(o)
A('</svg>')
# Aufruf: python3 -I skizze-erzeugen.py mit-namen.svg [nur-viertel.svg]
out=sys.argv[1] if len(sys.argv)>1 else 'Rabenwacht-Skizze-von-oben.svg'
open(out,'w').write("\n".join(o))
# Zweite Fassung: nur der Kartenteil (2050 breit), ohne Legende, Nummern und Einzelnamen; Viertel, Vorstädte und Burg bleiben
if len(sys.argv)>2:
    k=o[:i_n0]+o[i_n1:i_l0]+o[i_l1:]
    k[0]=k[0].replace(f'viewBox="0 0 {W} {H}" width="{W}"',f'viewBox="0 0 {MAPW} {H}" width="{MAPW}"')
    assert f'width="{MAPW}"' in k[0]
    k=[l.replace(f'<rect width="{W}" height="{H}" class="papier"',f'<rect width="{MAPW}" height="{H}" class="papier"') for l in k]
    open(sys.argv[2],'w').write("\n".join(k))
