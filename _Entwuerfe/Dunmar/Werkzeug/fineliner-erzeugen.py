# Dunmar als Federzeichnung (schwarzer Fineliner), ohne Namen. Entwurf zum Anschauen.
# Liest die Geometrie aus gen.py (gleiche Häuser, Strassen, Mauern) und zeichnet sie neu.
import math, random, sys
import os
# Aufruf: python3 fineliner-erzeugen.py aus.svg  (PNG danach per Playwright-Screenshot 2050x2000, Faktor 2)
_h=os.path.dirname(os.path.abspath(__file__))
_q=[p for p in ('gen.py',os.path.join(_h,'gen.py'),os.path.join(_h,'..','skizze-erzeugen.py')) if os.path.exists(p)][0]
src=open(_q,encoding='utf-8').read()
geo=src[:src.index('# ---------- svg ----------')]
exec(geo)
# gleiche Zufallsfolge wie in gen.py: Berge, dann Vorstädte
ms=[]
for i in range(60):
    x=random.uniform(820,2040); y=random.uniform(1500,2010)
    lim=1640+ (0 if x>1500 else (1500-x)*0.25)
    if x>1560: lim=1500-(x-1560)*0.45
    if y>lim+60: ms.append((y,x,random.uniform(55,95)))
for i in range(22):
    x=random.uniform(1720,2040); y=random.uniform(900,1500)
    if x>1700 and math.hypot(x-CX,y-CY)>760 and y>1380-(x-1720)*1.3: ms.append((y,x,random.uniform(50,85)))
brand=[]
for i in range(150):
    x=random.uniform(780,1230); y=random.uniform(150,355)
    if abs(x-1000)<24: continue
    if math.hypot(x-CX,y-CY)<R+60: continue
    brand.append((x,y,'h' if (i%5==0 and i<25) else ('r' if i%2 else 't')))
sonnv=[]
for i in range(110):
    t=random.random()
    px=SONNENTOR[0]-40-t*110+random.uniform(-55,55); py=SONNENTOR[1]+45+t*230+random.uniform(-40,40)
    if math.hypot(px-CX,py-CY)<R+55: continue
    if dist_poly((px,py),[SONNENTOR,(480,1520),(430,1680)])<16: continue
    sonnv.append((px,py,random.uniform(-30,30)))
hang=[]
for i in range(22):
    px=random.uniform(170,330); py=random.uniform(880,1130)
    if abs(py-1000)<22: continue
    hang.append((px,py))
gerb=[]
for i in range(18):
    px=random.uniform(1500,1680); py=random.uniform(330,560)
    if math.hypot(px-CX,py-CY)<R+50: continue
    if dist_poly((px,py),brook_out_n)<22: continue
    gerb.append((px,py))

rnd=random.Random(41)
W,H=2050,2000
INK='#15130f'; PAPER='#fbf8f0'
o=[]; A=o.append
def j(a=0.6): return rnd.uniform(-a,a)
def arc(b1,b2,r,step=2):
    bs=[]; b=b1
    while b<=b2: bs.append(pt(b%360,r)); b+=step
    return bs

A(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
A(f'''<defs>
<filter id="wob" x="-2%" y="-2%" width="104%" height="104%"><feTurbulence type="fractalNoise" baseFrequency="0.022" numOctaves="2" seed="11" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="5" xChannelSelector="R" yChannelSelector="G"/></filter>
<filter id="wob2" x="-2%" y="-2%" width="104%" height="104%"><feTurbulence type="fractalNoise" baseFrequency="0.09" numOctaves="1" seed="5" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="1.6" xChannelSelector="R" yChannelSelector="G"/></filter>
<pattern id="h1" width="4.2" height="4.2" patternUnits="userSpaceOnUse" patternTransform="rotate(38)"><line x1="0" y1="0" x2="0" y2="4.2" stroke="{INK}" stroke-width="0.75"/></pattern>
<pattern id="h2" width="2.8" height="2.8" patternUnits="userSpaceOnUse" patternTransform="rotate(38)"><line x1="0" y1="0" x2="0" y2="2.8" stroke="{INK}" stroke-width="0.8"/></pattern>
<pattern id="h3" width="3.4" height="3.4" patternUnits="userSpaceOnUse" patternTransform="rotate(-52)"><line x1="0" y1="0" x2="0" y2="3.4" stroke="{INK}" stroke-width="0.7"/></pattern>
<pattern id="dots" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="0.7" fill="{INK}"/><circle cx="6.5" cy="6.5" r="0.6" fill="{INK}"/></pattern>
</defs>''')
A(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')
A(f'<clipPath id="fr"><rect x="25" y="25" width="{W-50}" height="{H-50}"/></clipPath>')
A(f'<g clip-path="url(#fr)"><g filter="url(#wob)"><g filter="url(#wob2)" stroke="{INK}" fill="none" stroke-linecap="round" stroke-linejoin="round">')

# ---------- Hilfen ----------
def double(pl,w,lw=1.3,sm=True,dash=None):
    d=smooth(pl) if sm else path(pl)
    da=f' stroke-dasharray="{dash}"' if dash else ''
    A(f'<path d="{d}" stroke-width="{w+2*lw:.1f}" stroke-linecap="butt"{da}/>')
    A(f'<path d="{d}" stroke="{PAPER}" stroke-width="{w:.1f}" stroke-linecap="butt"/>')
def tree(x,y,r):
    n=rnd.randint(5,7); a0=rnd.uniform(0,6.28); d=''
    pts=[(x+r*math.cos(a0+k*6.283/n),y+r*math.sin(a0+k*6.283/n)) for k in range(n+1)]
    d=f'M{pts[0][0]:.1f},{pts[0][1]:.1f}'
    for k in range(n):
        d+=f' A{r*0.55:.1f},{r*0.55:.1f} 0 0 1 {pts[k+1][0]:.1f},{pts[k+1][1]:.1f}'
    A(f'<path d="{d}" fill="{PAPER}" stroke-width="0.9"/>')
    A(f'<path d="M{x+r*0.1:.1f},{y+r*0.75:.1f} q{r*0.5:.1f},{-r*0.1:.1f} {r*0.7:.1f},{-r*0.6:.1f} M{x-r*0.2:.1f},{y+r*0.45:.1f} q{r*0.45:.1f},{-r*0.05:.1f} {r*0.75:.1f},{-r*0.45:.1f}" stroke-width="0.6"/>')
def tuft(x,y):
    A(f'<path d="M{x:.1f},{y:.1f} l-2,-5 M{x:.1f},{y:.1f} l0.5,-6 M{x:.1f},{y:.1f} l3,-4.5" stroke-width="0.6"/>')
def house(x,y,w,h,rot,kind='gable',lw=1.05):
    if h>w:
        w,h=h,w; rot+=90
    a=math.radians(rot)
    # Schattenseite: Normale (0,1) gedreht, Licht von Nordwesten
    nx,ny=-math.sin(a),math.cos(a)
    s=1 if (nx+ny)>=0 else -1
    hw,hh=w/2,h/2
    g=[f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.0f})">']
    g.append(f'<rect x="{-hw:.1f}" y="{-hh:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{PAPER}" stroke="none"/>')
    e=0.9
    d=(f'M{-hw-e*rnd.random():.1f},{-hh+j(.3):.1f} L{hw+e*rnd.random():.1f},{-hh+j(.3):.1f} '
       f'M{hw+j(.3):.1f},{-hh-e*rnd.random():.1f} L{hw+j(.3):.1f},{hh+e*rnd.random():.1f} '
       f'M{hw+e*rnd.random():.1f},{hh+j(.3):.1f} L{-hw-e*rnd.random():.1f},{hh+j(.3):.1f} '
       f'M{-hw+j(.3):.1f},{hh+e*rnd.random():.1f} L{-hw+j(.3):.1f},{-hh-e*rnd.random():.1f}')
    g.append(f'<path d="{d}" stroke-width="{lw}"/>')
    t=''
    if kind=='flat':
        i=min(2.6,h*0.22)
        t+=f'M{-hw+i:.1f},{-hh+i:.1f} H{hw-i:.1f} V{hh-i:.1f} H{-hw+i:.1f} Z '
        k=-hw+i+1.5
        while k<hw-i-0.5:
            t+=f'M{k:.1f},{(hh-i) if s>0 else (-hh+i):.1f} l0,{-s*min(3.2,h*0.3):.1f} '; k+=2.6+rnd.random()
    else:
        ri=h*0.5 if kind=='hip' else 0
        if kind=='hip':
            t+=f'M{-hw:.1f},{-hh:.1f} L{-hw+ri:.1f},0 L{-hw:.1f},{hh:.1f} M{hw:.1f},{-hh:.1f} L{hw-ri:.1f},0 L{hw:.1f},{hh:.1f} '
        t+=f'M{-hw+ri:.1f},{j(.3):.1f} L{hw-ri:.1f},{j(.3):.1f} '
        k=-hw+ri+1.2+rnd.random()
        while k<hw-ri-0.8:
            t+=f'M{k:.1f},{s*0.6:.1f} L{k+j(.4):.1f},{s*(hh-0.9-rnd.random()*1.2):.1f} '; k+=2.5+rnd.random()*0.9
    g.append(f'<path d="{t}" stroke-width="0.6"/></g>')
    A(''.join(g))
def big(x,y,w,h,rot=0,cross=True):
    A(f'<g transform="rotate({rot} {x+w/2:.1f} {y+h/2:.1f})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PAPER}" stroke-width="2.2"/>')
    if w>=h:
        A(f'<rect x="{x}" y="{y+h/2:.1f}" width="{w}" height="{h/2:.1f}" fill="url(#h2)" stroke="none"/><path d="M{x},{y+h/2:.1f} h{w}" stroke-width="1.3"/>')
    else:
        A(f'<rect x="{x+w/2:.1f}" y="{y}" width="{w/2:.1f}" height="{h}" fill="url(#h2)" stroke="none"/><path d="M{x+w/2:.1f},{y} v{h}" stroke-width="1.3"/>')
    A('</g>')

# ---------- Land draussen ----------
west=[(0,0),(900,0),(760,260),(520,470),(330,760),(300,1100),(420,1500),(700,1800),(780,2000),(0,2000)]
roads=[[KORNTOR,(1000,300),(985,150),(1000,0)],[HAMMERTOR,(300,1010),(150,980),(0,1000)],[SONNENTOR,(480,1520),(430,1680),(520,1840),(600,2000)],[GERBERPF,(1560,580),(1640,520)]]
def near_mtn(x,y,m=0):
    return any(abs(x-mx)<s*1.1+m and my-s*1.3-m<y<my+12+m for my,mx,s in ms)
def free(x,y,m=0):
    if math.hypot(x-CX,y-CY)<R+70+m: return False
    if near_mtn(x,y,m): return False
    if any(dist_poly((x,y),r)<26+m for r in roads): return False
    if dist_poly((x,y),brook)<28+m: return False
    if 740-m<x<1260+m and 110-m<y<380+m: return False          # Brandstatt
    if 140-m<x<360+m and 730-m<y<1290+m: return False          # Hufgrund
    if 1470-m<x<1740+m and 300-m<y<590+m: return False         # Galgengrund
    if 330-m<x<640+m and 1430-m<y<1760+m: return False         # Späteinkehr
    if x>1790-m and y<290+m: return False                      # Windrose
    if not (20<x<W-20 and 20<y<H-20): return False
    return True
# Äcker im Norden und Osten: Parzellen mit Furchen
fields=[]
tries=0
while len(fields)<46 and tries<4000:
    tries+=1
    x=rnd.uniform(60,2000); y=rnd.uniform(40,1500)
    if inpoly((x,y),west) and rnd.random()<0.75: continue
    w=rnd.uniform(90,190); h=rnd.uniform(60,130); rot=rnd.choice([-18,-8,6,14,24,38])
    cs=[(x+dx*w/2,y+dy*h/2) for dx in (-1.1,0,1.1) for dy in (-1.1,0,1.1)]
    if not all(free(cx,cy,10) for cx,cy in cs): continue
    if any(math.hypot(x-fx,y-fy)<(max(w,h)+max(fw,fh))*0.56 for fx,fy,fw,fh,fr in fields): continue
    fields.append((x,y,w,h,rot))
for x,y,w,h,rot in fields:
    sp=rnd.choice([4.5,6,7.5]); d=''
    k=-h/2+sp/2
    while k<h/2:
        d+=f'M{-w/2+rnd.uniform(0,4):.1f},{k+j(.5):.1f} L{w/2-rnd.uniform(0,4):.1f},{k+j(.5):.1f} '; k+=sp
    A(f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot})"><path d="{d}" stroke-width="0.55"/><rect x="{-w/2:.0f}" y="{-h/2:.0f}" width="{w:.0f}" height="{h:.0f}" stroke-width="0.7" stroke-dasharray="14 3 2 3"/></g>')
# Bäume und Gras im grünen Westen, lockere Bäume sonst
n=0; tries=0
while n<330 and tries<9000:
    tries+=1
    x=rnd.uniform(25,900); y=rnd.uniform(25,1975)
    if not inpoly((x,y),west) or not free(x,y): continue
    if any(abs(x-fx)<fw*0.62 and abs(y-fy)<fh*0.7 for fx,fy,fw,fh,fr in fields): continue
    if rnd.random()<0.55:
        cx,cy=x,y
        for k in range(rnd.randint(1,4)):
            tree(cx+rnd.uniform(-16,16),cy+rnd.uniform(-12,12),rnd.uniform(6,10))
    else: tuft(x,y)
    n+=1
for k in range(70):
    x=rnd.uniform(900,2000); y=rnd.uniform(40,1450)
    if free(x,y,6) and not any(abs(x-fx)<fw*0.62 and abs(y-fy)<fh*0.7 for fx,fy,fw,fh,fr in fields):
        tree(x,y,rnd.uniform(6,9)) if rnd.random()<0.5 else tuft(x,y)
# Berge
for y,x,s in sorted(ms):
    A(f'<path d="M{x-s:.0f},{y:.0f} L{x-s*0.15:.0f},{y-s*1.25:.0f} L{x+s*0.2:.0f},{y-s*0.8:.0f} L{x+s*0.5:.0f},{y-s*1.05:.0f} L{x+s*1.1:.0f},{y:.0f}" fill="{PAPER}" stroke-width="1.7"/>')
    A(f'<path d="M{x-s*0.15:.0f},{y-s*1.25:.0f} L{x+s*0.2:.0f},{y-s*0.8:.0f} L{x+s*0.5:.0f},{y-s*1.05:.0f} L{x+s*1.1:.0f},{y:.0f} L{x+s*0.1:.0f},{y:.0f} L{x+s*0.05:.0f},{y-s*0.5:.0f} Z" fill="url(#h1)" stroke="none"/>')
    A(f'<path d="M{x-s*0.15:.0f},{y-s*1.25:.0f} L{x-s*0.3:.0f},{y-s*0.55:.0f} L{x+s*0.05:.0f},{y-s*0.75:.0f} L{x+s*0.1:.0f},{y-s*0.2:.0f} M{x-s*0.62:.0f},{y-s*0.42:.0f} l{s*0.12:.0f},{s*0.2:.0f} M{x-s*0.5:.0f},{y-s*0.2:.0f} l{s*0.1:.0f},{s*0.14:.0f}" stroke-width="0.9"/>')
# Strassen draussen
double(roads[0],15); double(roads[1],12); double(roads[2],12); double(roads[3],6,lw=0.9)
# Bach
bd=smooth(brook)
A(f'<path d="{bd}" stroke-width="15.5" stroke-linecap="butt"/><path d="{bd}" stroke="{PAPER}" stroke-width="12.6" stroke-linecap="butt"/>')
A(f'<path d="{bd}" stroke-width="0.6" stroke-dasharray="16 9 7 12" transform="translate(-2.2 1.2)"/><path d="{bd}" stroke-width="0.6" stroke-dasharray="9 14 18 10" transform="translate(2.4 -1)"/>')
# Graben: zwei Uferlinien mit Böschungsstrichen
g1=arc(160,360+118,R+20,1); g2=arc(160,360+118,R+40,1)
A(f'<path d="{path(g1)}" stroke-width="0.9"/><path d="{path(g2)}" stroke-width="0.9"/>')
d=''
b=160.0
while b<478:
    x1,y1=pt(b%360,R+20); x2,y2=pt(b%360,R+26+rnd.random()*3); d+=f'M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f} '
    x1,y1=pt((b+0.5)%360,R+40); x2,y2=pt((b+0.5)%360,R+34-rnd.random()*3); d+=f'M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f} '
    b+=1.0
A(f'<path d="{d}" stroke-width="0.6"/>')
# Stadtgrund: Papier, damit Felder und Bäume nicht durchscheinen
A(f'<circle cx="{CX}" cy="{CY}" r="{R+8}" fill="{PAPER}" stroke="none"/>')
# Bach in der Stadt nochmals
bi=smooth(brook_in)
A(f'<path d="{bi}" stroke-width="15.5" stroke-linecap="butt"/><path d="{bi}" stroke="{PAPER}" stroke-width="12.6" stroke-linecap="butt"/>')
A(f'<path d="{bi}" stroke-width="0.6" stroke-dasharray="16 9 7 12" transform="translate(-2.2 1.2)"/><path d="{bi}" stroke-width="0.6" stroke-dasharray="9 14 18 10" transform="translate(2.4 -1)"/>')
# Fels: Umriss und Schraffen
A(f'<path d="{path(rock,True)}" fill="{PAPER}" stroke-width="2.2"/>')
d=''
for i in range(len(rock)):
    x1,y1=rock[i]; x2,y2=rock[(i+1)%len(rock)]
    L=math.hypot(x2-x1,y2-y1); nst=int(L/4.5)
    for k in range(nst):
        t=(k+rnd.random()*0.6)/nst
        x=x1+(x2-x1)*t; y=y1+(y2-y1)*t
        dx,dy=1410-x,1385-y; LL=math.hypot(dx,dy); ln=rnd.choice([9,13,18,26,34]) if k%3 else rnd.uniform(30,46)
        d+=f'M{x:.1f},{y:.1f} l{dx/LL*ln:.1f},{dy/LL*ln:.1f} '
A(f'<path d="{d}" stroke-width="0.65"/>')
inner=[(1410+(x-1410)*0.80,1385+(y-1385)*0.80) for x,y in rock]
A(f'<path d="{path(inner,True)}" stroke-width="0.8" stroke-dasharray="20 5 3 5"/>')
# Wiesen, Gärten, Plätze
x,y,w,h=bleich
A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{PAPER}" stroke-width="0.9" stroke-dasharray="7 4"/>')
for k in range(26): tuft(x+8+rnd.random()*(w-16),y+10+rnd.random()*(h-14))
for (x,y,w,h) in gardens:
    A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}" stroke-width="0.9"/>')
    for k in range(int(w*h/260)): tree(x+8+rnd.random()*(w-16),y+8+rnd.random()*(h-16),rnd.uniform(5,7.5))
x,y,w,h=uebung
A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#dots)" stroke-width="0.9" stroke-dasharray="5 4"/>')
for (x,y,w,h) in greens:
    for k in range(rnd.randint(1,3)): tree(x+rnd.uniform(-w/4,w/4),y+rnd.uniform(-h/4,h/4),rnd.uniform(4.5,7))
for nme,(x,y,w,h) in squares.items():
    A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#dots)" stroke-width="1.1"/>')
A(f'<circle cx="1000" cy="972" r="7" fill="{PAPER}" stroke-width="1.4"/><circle cx="1000" cy="972" r="3" stroke-width="0.9"/>')
A(f'<circle cx="728" cy="1269" r="5.5" fill="{PAPER}" stroke-width="1.3"/><circle cx="1245" cy="675" r="4.5" fill="{PAPER}" stroke-width="1.2"/>')
A(f'<rect x="600" y="963" width="10" height="10" fill="url(#h2)" stroke-width="1.3"/>')
# Häuser
kinds={'ober':'hip','hammer':'flat'}
for (name,x,y,w,h,rot,col) in houses:
    k=kinds.get(name,'gable')
    if name in('markt','tor','sonnen','muehl') and rnd.random()<0.14: k='hip'
    house(x,y,w,h,rot,k)
# wichtige Gebäude
for nn,v in special.items():
    if not v: continue
    x,y,w,h=v; big(x,y,w,h)
A(f'<circle cx="1208" cy="1404" r="9" fill="{PAPER}" stroke-width="2"/><circle cx="1208" cy="1404" r="3.5" fill="{INK}" stroke="none"/>')   # Glockenturm
A(f'<rect x="1152" y="466" width="22" height="18" fill="{PAPER}" stroke-width="1.2"/><rect x="1152" y="466" width="22" height="18" fill="url(#dots)" stroke="none"/>')
for (x,y,w,h) in speicher: big(x,y,w,h)
for (x,y) in mills:
    big(x-11,y-9,22,18)
    A(f'<circle cx="{x-17}" cy="{y}" r="8" fill="{PAPER}" stroke-width="1.6"/><path d="M{x-25},{y} h16 M{x-17},{y-8} v16 M{x-22.6},{y-5.6} l11.2,11.2 M{x-22.6},{y+5.6} l11.2,-11.2" stroke-width="0.7"/>')
# Burg
kwall=[(1340,1262),(1420,1250),(1492,1285),(1528,1350),(1518,1428),(1462,1482),(1380,1496),(1318,1458),(1305,1385),(1315,1310)]
A(f'<path d="{path(kwall,True)}" fill="{PAPER}" stroke-width="8.4" stroke-linejoin="miter"/><path d="{path(kwall,True)}" stroke="{PAPER}" stroke-width="5"/>')
d=''
for i in range(len(kwall)):
    x1,y1=kwall[i]; x2,y2=kwall[(i+1)%len(kwall)]; L=math.hypot(x2-x1,y2-y1); nst=int(L/7)
    for k in range(1,nst):
        t=k/nst; x=x1+(x2-x1)*t; y=y1+(y2-y1)*t; ux,uy=(y2-y1)/L,-(x2-x1)/L
        d+=f'M{x-ux*2.4:.1f},{y-uy*2.4:.1f} L{x+ux*2.4:.1f},{y+uy*2.4:.1f} '
A(f'<path d="{d}" stroke-width="0.7"/>')
for (x,y) in kwall:
    A(f'<circle cx="{x}" cy="{y}" r="10" fill="{PAPER}" stroke-width="1.8"/><path d="M{x-7},{y+7} A10,10 0 0 0 {x+7},{y-7} Z" fill="url(#h2)" stroke="none"/><circle cx="{x}" cy="{y}" r="4.5" stroke-width="0.9"/>')
big(1385,1318,74,46); big(1400,1364,30,40); big(1345,1410,50,26)
A(f'<rect x="1440" y="1425" width="34" height="34" fill="url(#h2)" stroke-width="2.6"/><rect x="1448" y="1433" width="18" height="18" fill="{PAPER}" stroke-width="1.2"/><path d="M1448,1433 l18,18 M1466,1433 l-18,18" stroke-width="0.7"/>')
A(f'<circle cx="1478" cy="1300" r="19" fill="{PAPER}" stroke-width="2.4"/><path d="M1464.6,1313.4 A19,19 0 0 0 1491.4,1286.6 Z" fill="url(#h2)" stroke="none"/><circle cx="1478" cy="1300" r="9.5" fill="{PAPER}" stroke-width="1.2"/>')
A(f'<rect x="1322" y="1322" width="40" height="64" rx="8" fill="{PAPER}" stroke-width="0.9"/>')
for k in range(9): tree(1330+rnd.random()*24,1330+rnd.random()*48,rnd.uniform(4.5,6.5))
A(f'<rect x="1296" y="1362" width="16" height="22" fill="url(#h2)" stroke-width="2.2"/>')
double(rampe,7,lw=0.9)
# Alte Mauer
A(f'<path d="{path(alte)}" stroke-width="8"/><path d="{path(alte)}" stroke="{PAPER}" stroke-width="4.8"/>')
d=''
for i in range(len(alte)-1):
    x1,y1=alte[i]; x2,y2=alte[i+1]; L=math.hypot(x2-x1,y2-y1); nst=int(L/8)
    for k in range(1,nst):
        t=k/nst; x=x1+(x2-x1)*t; y=y1+(y2-y1)*t; ux,uy=(y2-y1)/L,-(x2-x1)/L
        d+=f'M{x-ux*2.3:.1f},{y-uy*2.3:.1f} L{x+ux*2.3:.1f},{y+uy*2.3:.1f} '
A(f'<path d="{d}" stroke-width="0.7"/>')
for i,(x,y) in enumerate(alte[1:-1]+[(858,1488),(958,1336),(1098,1241),(1258,1217)]):
    A(f'<rect x="{x-8}" y="{y-8}" width="16" height="16" fill="{PAPER}" stroke-width="1.8"/><path d="M{x-8},{y+8} L{x+8},{y-8} L{x+8},{y+8} Z" fill="url(#h2)" stroke="none"/>')
# Ringmauer: Doppellinie mit Zinnenstrichen
ra=arc(160,360+118,R,1)
A(f'<path d="{path(ra)}" stroke-width="12.5"/><path d="{path(ra)}" stroke="{PAPER}" stroke-width="8.6"/>')
d=''; b=160.0
while b<478:
    x1,y1=pt(b%360,R-4.2); x2,y2=pt(b%360,R+4.2); d+=f'M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f} '; b+=0.9
A(f'<path d="{d}" stroke-width="0.7"/>')
for seg in ([pt(118),(1548,1300)],[pt(160),(1300,1500)]):
    A(f'<path d="{path(seg)}" stroke-width="12.5"/><path d="{path(seg)}" stroke="{PAPER}" stroke-width="8.6"/>')
for b in [i*15 for i in range(24)]:
    if 118<b<160: continue
    x,y=pt(b)
    A(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="14" fill="{PAPER}" stroke-width="2.2"/><path d="M{x-9.9:.1f},{y+9.9:.1f} A14,14 0 0 0 {x+9.9:.1f},{y-9.9:.1f} Z" fill="url(#h2)" stroke="none"/><circle cx="{x:.1f}" cy="{y:.1f}" r="6.5" fill="{PAPER}" stroke-width="1"/>')
def gate(p,b,bigg=True):
    x,y=p; s=22 if bigg else 13
    A(f'<g transform="rotate({b} {x:.1f} {y:.1f})"><rect x="{x-s:.1f}" y="{y-s*0.7:.1f}" width="{2*s}" height="{s*1.4:.1f}" fill="{PAPER}" stroke-width="2.6"/><rect x="{x-s:.1f}" y="{y-s*0.7:.1f}" width="{s*0.62:.1f}" height="{s*1.4:.1f}" fill="url(#h2)" stroke-width="1.2"/><rect x="{x+s*0.38:.1f}" y="{y-s*0.7:.1f}" width="{s*0.62:.1f}" height="{s*1.4:.1f}" fill="url(#h2)" stroke-width="1.2"/><path d="M{x-s*0.38:.1f},{y:.1f} h{s*0.76:.1f}" stroke-width="0.8" stroke-dasharray="2 2"/></g>')
gate(KORNTOR,0); gate(HAMMERTOR,270); gate(SONNENTOR,225); gate(GERBERPF,54,False)
gate((1015,1272),-40,False); gate((1290,1218),5,False)
for g in (OGITTER,UGITTER):
    A(f'<circle cx="{g[0]:.1f}" cy="{g[1]:.1f}" r="11" fill="{PAPER}" stroke-width="2"/><path d="M{g[0]-7:.1f},{g[1]-3:.1f} h14 M{g[0]-7:.1f},{g[1]+3:.1f} h14 M{g[0]-3:.1f},{g[1]-7:.1f} v14 M{g[0]+3:.1f},{g[1]-7:.1f} v14" stroke-width="0.9"/>')
# Brücke über den Graben vor den Toren
for gp,b in ((KORNTOR,0),(HAMMERTOR,270),(SONNENTOR,225)):
    x1,y1=pt(b,R+18); x2,y2=pt(b,R+44)
    A(f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke-width="17" stroke-linecap="butt"/><path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke="{PAPER}" stroke-width="14" stroke-linecap="butt"/>')
# ---------- Vorstädte ----------
for x,y,k in brand:
    if k=='h': house(x+7,y+6,15,12,rnd.choice([0,0,10,-12]))
    elif k=='r':
        A(f'<path d="M{x:.0f},{y:.0f} h{rnd.uniform(6,15):.0f} M{x:.0f},{y:.0f} v{rnd.uniform(5,12):.0f} M{x+15:.0f},{y+12:.0f} h-{rnd.uniform(4,10):.0f} M{x+15:.0f},{y+12:.0f} v-{rnd.uniform(3,9):.0f}" stroke-width="1"/><path d="M{x+3:.0f},{y+9:.0f} l4,-5 l3,4 l3,-5" stroke-width="0.5"/>')
    else:
        A(f'<path d="M{x:.0f},{y+10:.0f} l7,-12 l7,12 z" fill="{PAPER}" stroke-width="0.9"/><path d="M{x+7:.0f},{y-2:.0f} v12" stroke-width="0.5"/>')
for px,py,r in sonnv: house(px+8,py+6.5,16,13,r)
for px,py in hang: house(px+9,py+7,18,14,rnd.choice([0,0,6,-6]))
A('<rect x="190" y="760" width="120" height="80" stroke-width="1.1" stroke-dasharray="8 5"/>')
for k in range(14): tuft(200+rnd.random()*100,775+rnd.random()*60)
A(f'<rect x="170" y="1170" width="130" height="95" rx="8" fill="{PAPER}" stroke-width="1.1"/>')
d=''
for i in range(28):
    x=180+(i%7)*17+6; y=1182+(i//7)*20; d+=f'M{x},{y} v10 M{x-4},{y+3} h8 '
A(f'<path d="{d}" stroke-width="0.9"/>')
for px,py in gerb: house(px+8,py+6.5,16,13,rnd.choice([0,12,-10,25]))
A(f'<circle cx="1700" cy="470" r="15" fill="{PAPER}" stroke-width="1.3" stroke-dasharray="4 3"/><path d="M1700,458 v24 M1700,458 h11 M1711,458 v6" stroke-width="1.5"/>')
A('</g></g></g>')
# Rahmen und Windrose (ohne Schrift ausser N)
A(f'<g stroke="{INK}" fill="none" filter="url(#wob2)"><rect x="14" y="14" width="{W-28}" height="{H-28}" stroke-width="3"/><rect x="24" y="24" width="{W-48}" height="{H-48}" stroke-width="0.9"/>')
cx,cy=1900,170
A(f'<circle cx="{cx}" cy="{cy}" r="58" fill="{PAPER}" stroke-width="1.6"/><circle cx="{cx}" cy="{cy}" r="50" stroke-width="0.7"/>')
A(f'<path d="M{cx},{cy-74} L{cx+11},{cy} L{cx},{cy+74} L{cx-11},{cy} Z M{cx-74},{cy} L{cx},{cy-11} L{cx+74},{cy} L{cx},{cy+11} Z" fill="{PAPER}" stroke-width="1.3"/>')
A(f'<path d="M{cx},{cy-74} L{cx+11},{cy} L{cx},{cy} Z M{cx},{cy+74} L{cx-11},{cy} L{cx},{cy} Z M{cx-74},{cy} L{cx},{cy-11} L{cx},{cy} Z M{cx+74},{cy} L{cx},{cy+11} L{cx},{cy} Z" fill="url(#h2)" stroke="none"/>')
A(f'<path d="M{cx-9},{cy-84} v-22 l18,22 v-22" stroke-width="2.2" stroke-linejoin="miter"/></g>')
A('</svg>')
out=sys.argv[1] if len(sys.argv)>1 else 'dunmar-fineliner.svg'
open(out,'w',encoding='utf-8').write('\n'.join(o))
print(len(houses),len(fields),len(ms))
