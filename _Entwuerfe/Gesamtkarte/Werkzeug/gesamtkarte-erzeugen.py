#!/usr/bin/env python3
"""Gesamtkarte von Nordgar (Süden): Rabenwacht, Stadt am Wasser, Dunmar.

Aufruf:  python3 -I gesamtkarte-erzeugen.py <Ordner _Entwuerfe> <Ausgabeordner>
Schreibt: Gesamtkarte-Skizze.svg (mit Legende, fuer das PNG) und
          Gesamtkarte-anklickbar.html (aus karte-vorlage.html).
Die Stadtskizzen von Dunmar und Rabenwacht (und der Stadt am Wasser, sobald
eine Skizze vorliegt) werden zur Bauzeit gelesen und massstaeblich eingesetzt.
Massstab: 1 Karteneinheit = M Meter (unten). Karte 2000 x 2000 Einheiten.
"""
import math, random, re, json, sys, os
random.seed(11)
ENT = sys.argv[1]; OUT = sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
MW, MH, M = 2000, 2000, 12.0

# ---------------------------------------------------------------- Namen
# Namen aus dem Entwurf «Vellamar». Stadtname von Christoph am 20.12.2026 entschieden, die übrigen sind Vorschläge.
NAME_STADT = 'Vellamar'
NAME_STADT_SUB = 'Stadt am Wasser'
NAME_SEE = 'Ondrasee'
NAME_UMFAHRUNG = 'Ochsengraben'
NAME_WASSERWEG = 'Kornader'

# ---------------------------------------------------------------- Helfer
def smooth(pl):
    d = f"M{pl[0][0]:.1f},{pl[0][1]:.1f}"
    for i in range(len(pl)-1):
        p0 = pl[max(i-1, 0)]; p1 = pl[i]; p2 = pl[i+1]; p3 = pl[min(i+2, len(pl)-1)]
        c1 = (p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6)
        c2 = (p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d
def sample(pl, n=14):
    """Punkte auf der geglaetteten Kurve (fuer Abstaende und Laengen)."""
    out = []
    for i in range(len(pl)-1):
        p0 = pl[max(i-1, 0)]; p1 = pl[i]; p2 = pl[i+1]; p3 = pl[min(i+2, len(pl)-1)]
        c1 = (p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6)
        c2 = (p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6)
        for k in range(n):
            t = k/n; u = 1-t
            out.append((u**3*p1[0]+3*u*u*t*c1[0]+3*u*t*t*c2[0]+t**3*p2[0],
                        u**3*p1[1]+3*u*u*t*c1[1]+3*u*t*t*c2[1]+t**3*p2[1]))
    out.append(pl[-1]); return out
def length(pl): 
    s = sample(pl); return sum(math.dist(s[i], s[i+1]) for i in range(len(s)-1))
def dist_seg(p, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]; L = dx*dx+dy*dy
    t = 0 if L == 0 else max(0, min(1, ((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L))
    return math.hypot(p[0]-(a[0]+t*dx), p[1]-(a[1]+t*dy))
def dist_pl(p, pl): return min(dist_seg(p, pl[i], pl[i+1]) for i in range(len(pl)-1))
def inpoly(p, poly):
    x, y = p; c = False; n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i+1) % n]
        if (y1 > y) != (y2 > y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: c = not c
    return c
def poly(pl): return "M"+" L".join(f"{x:.1f},{y:.1f}" for x, y in pl)+" Z"
def km(px): return px*M/1000

# ---------------------------------------------------------------- Stadtskizzen einsetzen
EMB = {
 'dunmar':     dict(file='Dunmar/Dunmar-Skizze-von-oben.svg',         mpp=1000/1200, center=(560, 1670), src_center=(1000, 1000)),
 'rabenwacht': dict(file='Rabenwacht/Rabenwacht-Skizze-von-oben.svg', mpp=0.75,      origin=(1310, 560)),
 'vellamar': dict(file='Vellamar/Vellamar-Skizze-von-oben.svg', mpp=0.75,     origin=(768.75, 991.25)),
}
for e in EMB.values():
    e['s'] = e['mpp']/M
    if 'origin' not in e:
        e['origin'] = (e['center'][0]-e['src_center'][0]*e['s'], e['center'][1]-e['src_center'][1]*e['s'])
    e['rect'] = (e['origin'][0], e['origin'][1], 2050*e['s'], 2000*e['s'])
def E(name, p):
    e = EMB[name]; return (e['origin'][0]+p[0]*e['s'], e['origin'][1]+p[1]*e['s'])

def prefix(s, p):
    s = re.sub(r'\bid="([\w-]+)"', lambda m: f'id="{p}{m[1]}"', s)
    s = re.sub(r'url\(#([\w-]+)\)', lambda m: f'url(#{p}{m[1]})', s)
    s = re.sub(r'href="#([\w-]+)"', lambda m: f'href="#{p}{m[1]}"', s)
    s = re.sub(r'class="([^"]+)"', lambda m: 'class="'+' '.join(p+c for c in m[1].split())+'"', s)
    s = re.sub(r'<style>(.*?)</style>', lambda m: '<style>'+re.sub(r'\.([A-Za-z][\w-]*)', lambda k: '.'+p+k[1], m[1])+'</style>', s, flags=re.S)
    return s
def embed(name):
    e = EMB[name]; path = os.path.join(ENT, e['file'])
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'<metadata>.*?</metadata>', '', s, flags=re.S)
    defs = re.search(r'<defs>(.*?)</defs>', s, flags=re.S).group(1)
    body = s[s.index('</defs>')+7:s.rindex('</svg>')]
    # Hintergruende weg: Papier, Gruenflaechen ueber die ganze Karte, Dunmars Wiese (wird in der Gesamtkarte gezeichnet)
    body = re.sub(r'<rect width="(2700|2050)" height="2000"[^>]*/>', '', body)
    body = re.sub(r'<path d="M0,0 L900,0 L760,260[^>]*/>', '', body)
    # Kompass weg
    i = body.find('>N</text>')
    if i > 0:
        a = body.rfind('<g transform="translate(', 0, i); b = body.find('</g>', i)
        if a > 0 and b > 0 and body.count('<g', a, b) == 1: body = body[:a]+body[b+4:]
    defs = re.sub(r'<filter id="paper".*?</filter>', '', defs, flags=re.S)
    p = name[:2]+'-'
    return prefix(defs, p), prefix(body, p)

# ---------------------------------------------------------------- Landschaft
# Sturmgebiet (Nordosten)
STORM = [(1185, -20), (1240, 140), (1323, 277), (1450, 420), (1570, 554), (1723, 708), (1860, 780), (2020, 830)]
OUTLET = (1570, 554)
# Grauach: aus dem Sturmgebiet, an Rabenwacht vorbei, bis zur Gabelung
RIV_R = [(-40, 1612), (250, 1545), (520, 1470), (800, 1440), (1100, 1440), (1400, 1410), (1700, 1350), (2090, 1295)]  # aus Rabenwacht/skizze-erzeugen.py
rw = [E('rabenwacht', p) for p in reversed(RIV_R)]
# Anschlusspunkte aus Vellamar/skizze-erzeugen.py (Skizzen-Pixel)
H_RIVIN = [(2120, 150), (1880, 275), (1680, 400), (1500, 520)]     # Grauach bis zur Gabelung «der Bug»
H_GRAUOUT = [(130, 1500), (40, 1470), (-60, 1430)]                  # Ausfluss aus dem Ondrasee
H_KORNADER = [(545, 1800), (560, 1880), (590, 1950), (612, 2020)]   # Anfang der Kornader
H_MAINROAD = [(2120, 545), (1900, 640), (1750, 780), (1670, 950), (1590, 1130), (1480, 1290), (1370, 1420), (1250, 1580), (1150, 1780), (1090, 2020)]
H_WEST = (-20, 470)
GRAUACH1 = [(1600, 528), OUTLET, (1505, 606)] + rw + [(1250, 682), (1165, 724), (1092, 790), (1035, 878), (992, 938), (950, 974)] + [E('vellamar', p) for p in H_RIVIN]
LAKE_C = E('vellamar', (500, 1510)); LAKE_R = (30, 22)
# Grauach ab dem See nach Westen
GRAUACH2 = [E('vellamar', p) for p in H_GRAUOUT] + [(735, 1072), (670, 1085), (585, 1135), (470, 1215), (365, 1320), (285, 1470), (232, 1640), (190, 1830), (150, 2030)]
# Ysra: Bergbach durch Dunmar, ab dem Unteren Gitter als Kanal «Kornader» zum See
Y_OUT = E('dunmar', (1760, 120)); Y_IN = E('dunmar', (1900, 1330))
YSRA_UP = [(800, 1850), (720, 1775), (650, 1722), Y_IN]
YSRA = [Y_OUT, (620, 1580), (648, 1520), (700, 1420), (760, 1300), (800, 1200), (812, 1140)] + [E('vellamar', p) for p in reversed(H_KORNADER)]
# Strassen
D_N = E('dunmar', (1000, 0)); D_W = E('dunmar', (0, 1000)); D_S = E('dunmar', (600, 2000))
# Anschlusspunkte aus Rabenwacht/Lage-und-Fluss.md
R_S = E('rabenwacht', (438, 2000)); R_NE = E('rabenwacht', (1214, 0)); R_W = E('rabenwacht', (0, 1215))
ROAD_MAIN = [D_N, (572, 1560), (610, 1515), (668, 1478), (730, 1400), (790, 1280), (828, 1180), (836, 1135)] + [E('vellamar', p) for p in reversed(H_MAINROAD)] + [(960, 1000), (1050, 940), (1140, 860), (1230, 775), (1303, 714), R_S]
ROAD_PASS = [R_NE, (1378, 510), (1328, 440), (1245, 364), (1152, 282), (1070, 195), (1000, 95), (950, -10)]
ROAD_W = [D_W, (440, 1690), (330, 1665), (232, 1640), (120, 1622), (-10, 1600)]
ROAD_S = [D_S, (522, 1790), (500, 1890), (492, 2010)]
ROAD_HW = [E('vellamar', H_WEST), (700, 1000), (560, 962), (400, 930), (250, 900), (-10, 880)]
ROAD_NB = [R_W, (1240, 640), (1100, 662), (960, 742), (850, 850), (785, 950), (764, 1000), E('vellamar', H_WEST)]
ROADS = [(ROAD_MAIN, 1), (ROAD_PASS, 1), (ROAD_W, 1), (ROAD_S, 1), (ROAD_HW, 1), (ROAD_NB, 0)]
WATER = [GRAUACH1, GRAUACH2, YSRA, YSRA_UP]
S_WATER = [sample(w, 8) for w in WATER]; S_ROADS = [sample(r, 8) for r, _ in ROADS]
S_STORM = sample(STORM, 10)
STORM_POLY = S_STORM + [(2020, -20)]
def near_water(p, d): return any(dist_pl(p, w) < d for w in S_WATER)
def near_road(p, d): return any(dist_pl(p, r) < d for r in S_ROADS)
def in_emb(p, pad=0):
    for e in EMB.values():
        x, y, w, h = e['rect']
        if x-pad < p[0] < x+w+pad and y-pad < p[1] < y+h+pad: return True
    return False
def in_city(p, pad=0): return False

# Berge
MT_ZONES = [
 [(215, -10), (1075, -10), (1062, 95), (960, 190), (760, 232), (560, 215), (400, 300), (290, 262), (235, 120)],          # Norden / Westen
 [(1625, 650), (1760, 760), (2010, 880), (2010, 2010), (1740, 2010), (1700, 1700), (1640, 1400), (1585, 1120), (1560, 880), (1578, 720)],  # Osten
 [(655, 1800), (760, 1770), (900, 1752), (1200, 1790), (1500, 1740), (1745, 1700), (1745, 2010), (585, 2010), (600, 1850)],  # Sueden
 [(250, 1905), (430, 1862), (452, 2010), (228, 2010)],
]
mts = []
for z in MT_ZONES:
    xs = [p[0] for p in z]; ys = [p[1] for p in z]; tries = 0
    target = int(abs(sum(z[i][0]*z[(i+1) % len(z)][1]-z[(i+1) % len(z)][0]*z[i][1] for i in range(len(z))))/2/2500)
    got = 0
    while got < target and tries < 6000:
        tries += 1
        p = (random.uniform(min(xs), max(xs)), random.uniform(min(ys), max(ys)))
        if not inpoly(p, z) or near_water(p, 16) or near_road(p, 22) or in_emb(p, 18): continue
        if any(math.dist(p, q[:2]) < 36 for q in mts): continue
        mts.append((p[0], p[1], random.choice([random.uniform(40, 60), random.uniform(60, 96)]))); got += 1
# Klippen am Rand des Sturmgebiets
cl = []
acc = 0
for i in range(len(S_STORM)-1):
    a, b = S_STORM[i], S_STORM[i+1]; acc += math.dist(a, b)
    if acc > 30:
        acc = 0
        if math.dist(a, OUTLET) < 42: continue
        dx, dy = b[0]-a[0], b[1]-a[1]; L = math.hypot(dx, dy)
        cl.append((a[0]+dy/L*10, a[1]-dx/L*10+14, random.uniform(34, 50)))
# --- Stand 21.12.2026: geschlossene Bergkette am Sturmgebiet, Felsenpass weiter links ---
# Eigener Zufallsgenerator, damit Wald, Felder und die uebrigen Berge gleich bleiben.
rm = random.Random(21)
S_PASS = sample(ROAD_PASS, 10)
# Band auf der Landseite der Sturmgrenze: oben 95 breit, am Auslass 70
BAND_E, BAND_I = [], []
tot = 0
for i in range(len(S_STORM)-1):
    a, b = S_STORM[i], S_STORM[i+1]; dx, dy = b[0]-a[0], b[1]-a[1]; L = math.hypot(dx, dy)
    if a[0] > 1730: break
    wdt = max(70, 95-25*tot/800); tot += L
    BAND_E.append(a); BAND_I.append((a[0]-dy/L*wdt, a[1]+dx/L*wdt))
BAND = BAND_E + BAND_I[::-1]
EAST_X = [(1590, 580), (1640, 640), (1625, 650), (1578, 720), (1560, 880), (1538, 800), (1530, 640)]   # schliesst die Luecke suedlich des Auslasses
def road_free(p, w): return dist_pl(p, S_PASS) > w/2+8 and not any(dist_pl(p, r) < w/2+8 for r in S_ROADS)
# Berge im neuen Durchgang entfernen (alte Kette reichte weiter nach Osten)
def pass_x(y):
    return min(S_PASS, key=lambda q: abs(q[1]-y))[0]
mts = [m for m in mts if not (m[1] < 300 and m[0] > 600 and (m[0] > pass_x(m[1])-44 or dist_pl(m[:2], S_PASS) < m[2]/2+10))]
cl = [c for c in cl]
# Stand 23.12.2026: Pass nochmals weiter links, der Keil zwischen Strasse und Band wird mit Bergen gefuellt
PASS_E = [(960, -10), (1100, -10), (1160, 140), (1240, 275), (1170, 290), (1078, 198), (1008, 95)]
for z, dens, gap in ((BAND, 1500, 27), (EAST_X, 2000, 32), (PASS_E, 1500, 27)):
    xs = [q[0] for q in z]; ys = [q[1] for q in z]; tries = got = 0
    target = int(abs(sum(z[i][0]*z[(i+1) % len(z)][1]-z[(i+1) % len(z)][0]*z[i][1] for i in range(len(z))))/2/dens)
    while got < target and tries < 9000:
        tries += 1
        q = (rm.uniform(min(xs), max(xs)), rm.uniform(min(ys), max(ys))); w = rm.choice([rm.uniform(40, 58), rm.uniform(58, 86)])
        if not inpoly(q, z) or in_emb(q, 18) or not road_free(q, w): continue
        if math.dist(q, OUTLET) > 95 and near_water(q, 16): continue
        if any(math.dist(q, m[:2]) < gap for m in mts): continue
        mts.append((q[0], q[1], w)); got += 1
# Am Auslass stehen Berge ueber dem Fluss: er kommt aus den Bergen heraus
mts += [(1588, 566, 62), (1560, 590, 72), (1532, 612, 66), (1548, 566, 54)]
# Klippen auch am Auslass (vorher Luecke)
for a in S_STORM:
    if math.dist(a, OUTLET) < 42 and not any(math.dist(a, c[:2]) < 26 for c in cl):
        cl.append((a[0]-8, a[1]+18, rm.uniform(34, 50)))
def mountain(x, y, w, fill='#b5aa98'):
    h = w*(0.7+0.15*((x*0.618+y*0.371) % 1))
    pts = [(x-w/2, y), (x-w*0.08, y-h), (x+w*0.08, y-h*0.66), (x+w*0.2, y-h*0.8), (x+w/2, y)]
    ridge = [(x-w*0.08, y-h), (x-w*0.16, y-h*0.42), (x, y-h*0.56), (x+w*0.03, y-h*0.12)]
    return (f'<path d="{poly(pts)}" fill="{fill}" stroke="#5a4c3a" stroke-width="1.3" stroke-linejoin="round"/>'
            f'<path d="M{" L".join(f"{a:.1f},{b:.1f}" for a, b in ridge)}" fill="none" stroke="#5a4c3a" stroke-width="1"/>')

# Wald
FOREST_C = [(150, 300, 70), (120, 620, 60), (190, 900, 55), (95, 1180, 60), (80, 1450, 50), (90, 1800, 55), (340, 1820, 40),
            (430, 520, 45), (620, 420, 40), (1130, 420, 38), (1420, 1180, 45), (1240, 1500, 50), (1000, 1560, 40), (480, 1000, 36), (1480, 900, 34), (350, 1050, 30)]
trees = []
for cx, cy, r in FOREST_C:
    for _ in range(int(r*r/42)):
        a = random.uniform(0, 6.283); d = r*math.sqrt(random.random())
        p = (cx+d*math.cos(a), cy+d*math.sin(a)*0.8)
        if near_water(p, 9) or near_road(p, 7) or in_emb(p, 6) or in_city(p, 10) or inpoly(p, STORM_POLY): continue
        if any(inpoly(p, z) for z in MT_ZONES): continue
        trees.append((p[0], p[1], random.uniform(3.0, 5.2)))
trees.sort(key=lambda t: t[1])

# Doerfer und Hoefe (ohne Namen)
HAMLETS = [(923, 600), (1150, 620), (1246, 1015), (1330, 1246), (1080, 1300), (860, 1420), (1010, 1180), (700, 1560), (430, 1420),
           (292, 785), (262, 1108), (560, 880), (720, 720), (1480, 1050), (1180, 880), (380, 1600), (150, 1560), (620, 1215), (1500, 1480), (940, 1650), (1260, 1690)]
houses = []
for hx, hy in HAMLETS:
    n = random.randint(4, 8)
    for _ in range(n):
        p = (hx+random.uniform(-9, 9), hy+random.uniform(-7, 7))
        if near_water(p, 5): continue
        houses.append((p[0], p[1], random.uniform(1.4, 2.1), random.uniform(1.1, 1.6), random.uniform(-40, 40)))
# Felder im Flussland
fields = []
tries = 0
while len(fields) < 120 and tries < 9000:
    tries += 1
    if tries % 3 == 0:
        hx, hy = random.choice(HAMLETS); p = (hx+random.uniform(-45, 45), hy+random.uniform(-40, 40))
    else:
        p = (random.uniform(120, 1560), random.uniform(380, 1760))
        if not near_water(p, 115): continue
    w, h = random.uniform(15, 30), random.uniform(11, 20)
    c = (p[0]+w/2, p[1]+h/2)
    if near_water(c, 15) or near_road(c, 13) or in_emb(c, 16) or in_city(c, 14) or inpoly(c, STORM_POLY): continue
    if any(inpoly(c, z) for z in MT_ZONES) or any(math.dist(c, (t[0], t[1])) < 13 for t in trees): continue
    if any(abs(c[0]-f[4][0]) < (w+f[2])/2+3 and abs(c[1]-f[4][1]) < (h+f[3])/2+3 for f in fields): continue
    fields.append((p[0], p[1], w, h, c, random.choice(['f1', 'f2']), random.uniform(-14, 14)))

fields = [f for f in fields if not (inpoly(f[4], BAND) or inpoly(f[4], EAST_X) or inpoly(f[4], PASS_E) or dist_pl(f[4], S_PASS) < 14)]
trees = [t for t in trees if not (inpoly(t[:2], BAND) or inpoly(t[:2], PASS_E) or dist_pl(t[:2], S_PASS) < 7)]

# ---------------------------------------------------------------- SVG
def build(with_legend):
    W = 2700 if with_legend else MW
    o = []; A = o.append
    A(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {MH}"' + (f' width="{W}" height="{MH}" style="--u:2.3"' if with_legend else ' id="map" role="img" aria-label="Gesamtkarte von Nordgar mit Rabenwacht, Vellamar und Dunmar"') + ' font-family="Alegreya, Liberation Serif, DejaVu Serif, Georgia, serif">')
    A('<defs>')
    A('<filter id="paper" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="4" seed="9"/><feColorMatrix values="0 0 0 0 0.45  0 0 0 0 0.33  0 0 0 0 0.15  0 0 0 0.22 0"/></filter>')
    A('<pattern id="grass" width="7" height="7" patternUnits="userSpaceOnUse"><path d="M1.4 2.6 l.6 -1.5 l.6 1.5 M4.8 6 l.6 -1.5 l.6 1.5" stroke="#8a9a5b" stroke-width=".3" fill="none" opacity=".5"/></pattern>')
    A('<pattern id="f1" width="3.2" height="3.2" patternUnits="userSpaceOnUse" patternTransform="rotate(18)"><path d="M0 1.6 h3.2" stroke="#b39a52" stroke-width=".45" opacity=".7"/></pattern>')
    A('<pattern id="f2" width="3.2" height="3.2" patternUnits="userSpaceOnUse" patternTransform="rotate(-62)"><path d="M0 1.6 h3.2" stroke="#b39a52" stroke-width=".45" opacity=".7"/></pattern>')
    A('<pattern id="wave" width="16" height="9" patternUnits="userSpaceOnUse"><path d="M2 4.5 q2 -2 4 0 t4 0" stroke="#3f7396" stroke-width=".5" fill="none" opacity=".5"/></pattern>')
    A(f'<clipPath id="mapclip"><rect width="{MW}" height="{MH}"/></clipPath><clipPath id="embclip"><rect width="2050" height="2000"/></clipPath>')
    A(f'<clipPath id="stormclip"><path d="{smooth(STORM)} L2020,-20 Z"/></clipPath>')
    A(f'<path id="tp-g1" d="{smooth([(1030, 842), (1085, 783), (1170, 722), (1250, 688)])}"/>')
    A(f'<path id="tp-g2" d="{smooth([(300, 1395), (360, 1290), (465, 1190), (585, 1118), (690, 1080)])}"/>')
    A(f'<path id="tp-y" d="{smooth([(640, 1508), (692, 1410), (752, 1290), (792, 1190)])}"/>')
    A(f'<path id="tp-r" d="{smooth([(1050, 940), (1140, 860), (1230, 775), (1310, 715)])}"/>')
    A(f'<path id="tp-p" d="{smooth([(1075, 200), (1152, 282), (1242, 362)])}"/>')
    embs = {}
    for name in EMB:
        d, b = embed(name); embs[name] = b; A(d)
    A('''<style>
.lb{font-size:calc(min(var(--u,2.3),2.6)*var(--fs,14)*1px);paint-order:stroke;stroke:#f3e6c4;stroke-width:calc(min(var(--u,2.3),2.6)*4px);stroke-linejoin:round;fill:#2d2114}
.city{font-weight:bold;letter-spacing:.08em;text-anchor:middle;--fs:21}
.csub{font-style:italic;text-anchor:middle;--fs:13;fill:#4a3a22}
.land{font-style:italic;font-weight:bold;letter-spacing:.14em;text-anchor:middle;--fs:17;fill:#4a3a22}
.wat{font-style:italic;fill:#1f4f73;stroke:#d5e6ef;letter-spacing:.16em;text-anchor:middle;--fs:16}
.wat.s{--fs:11.5;letter-spacing:.04em}
.rd{font-style:italic;fill:#5a4630;text-anchor:middle;--fs:11.5}
.out{font-style:italic;fill:#4a3a22;--fs:12}
svg:not(.near) .emb text{display:none}
.road{vector-effect:non-scaling-stroke;fill:none;stroke-linecap:round}
</style>''')
    A('</defs>')
    A(f'<g clip-path="url(#mapclip)">')
    A(f'<rect width="{MW}" height="{MH}" fill="#ead9ae"/>')
    if with_legend: A(f'<rect width="{MW}" height="{MH}" filter="url(#paper)"/>')
    # fruchtbares Land (deckende Farbe, damit sich Ueberlappungen nicht abzeichnen)
    G = '#d1cf9c'
    dz = [E('dunmar', p) for p in [(0, 0), (900, 0), (760, 260), (520, 470), (330, 760), (300, 1100), (420, 1500), (700, 1800), (780, 2000), (0, 2000)]]
    green = []
    green.append(f'<path d="{smooth(GRAUACH1[1:])}" fill="none" stroke-width="250" stroke-linecap="round" stroke-linejoin="round"/>')
    green.append(f'<path d="{smooth(GRAUACH2)}" fill="none" stroke-width="290" stroke-linecap="round"/>')
    green.append(f'<path d="{smooth(YSRA[2:8])}" fill="none" stroke-width="130" stroke-linecap="round"/>')
    green.append(f'<ellipse cx="{LAKE_C[0]+40:.0f}" cy="{LAKE_C[1]-30:.0f}" rx="230" ry="190" stroke="none"/>')
    green.append(f'<path d="{poly(dz)}" stroke="none"/>')
    green.append(f'<path d="{poly([(250, 1480), dz[1], dz[2], dz[3], dz[4], dz[5], dz[6], dz[7], dz[8], (520, 1800), (300, 1900), (100, 1900)])}" stroke="none"/>')
    green.append(f'<path d="{smooth([(330, -20), (215, 130), (270, 290), (330, 520), (240, 800), (300, 1050), (200, 1300)])} L-20,1300 L-20,-20 Z" stroke="none"/>')
    green.append(f'<path d="M-20,1250 L300,1250 L330,2020 L-20,2020 Z" stroke="none"/>')
    soft = [g.replace('stroke-width="250"', 'stroke-width="340"').replace('stroke-width="290"', 'stroke-width="390"').replace('stroke-width="130"', 'stroke-width="200"').replace('rx="230" ry="190"', 'rx="280" ry="235"') for g in green[:4]]
    A('<g fill="#ded4a5" stroke="#ded4a5">'+''.join(soft)+'</g>')
    A(f'<g fill="{G}" stroke="{G}">'+''.join(green)+'</g>')
    A('<g fill="url(#grass)" stroke="url(#grass)" opacity=".8">'+''.join(green[4:])+'</g>')
    # Felder
    for x, y, w, h, c, pat, rot in fields:
        A(f'<g transform="rotate({rot:.0f} {c[0]:.1f} {c[1]:.1f})"><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="1.5" fill="#dccf8d" opacity=".8"/><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="1.5" fill="url(#{pat})" stroke="#9a8a52" stroke-width=".35" stroke-dasharray="1.6 1.2"/></g>')
    # Sturmgebiet
    A(f'<path d="{smooth(STORM)} L2020,-20 Z" fill="#aebfcd" stroke="#55606e" stroke-width="2"/>')
    A('<g clip-path="url(#stormclip)" fill="none" stroke-linecap="round">')
    SC = (1745, 330)
    for k in range(5):
        pts = []
        for i in range(60):
            a = k*1.2566+i*0.16; r = 26+i*6.6
            pts.append((SC[0]+r*math.cos(a), SC[1]+r*math.sin(a)*0.85))
        A(f'<path d="{smooth(pts)}" stroke="{["#5d6c7d", "#dfe7ee", "#75849a", "#eef2f6", "#66758a"][k]}" stroke-width="{[13, 9, 16, 7, 11][k]}" opacity=".55"/>')
    for bx, by in [(1560, 300), (1840, 200), (1700, 560), (1900, 520), (1480, 130)]:
        A(f'<path d="M{bx},{by} l-9,20 l11,-3 l-12,26 l13,-5 l-10,24" stroke="#fff7c9" stroke-width="2.2"/>')
    A('</g>')
    # Wasser
    def water(pl, w, cap='round'):
        d = smooth(pl)
        return (f'<path d="{d}" fill="none" stroke="#4f86ab" stroke-width="{w+1.4}" stroke-linecap="{cap}"/>', f'<path d="{d}" fill="none" stroke="#9cc5de" stroke-width="{w}" stroke-linecap="{cap}"/>')
    ws = [water(GRAUACH1[1:], 120/M, 'butt'), water(GRAUACH2, 130*0.75/M, 'butt'), water(YSRA, 0.95), water(YSRA_UP, 0.7)]
    A(''.join(c for c, _ in ws)); A(''.join(f for _, f in ws))
    # Hafenbecken vor Dunmar (Vorschlag), liegt unter der Stadtskizze
    hb = (Y_OUT[0]+1.5, Y_OUT[1]-9)
    A(f'<rect x="{hb[0]-3:.1f}" y="{hb[1]-2.5:.1f}" width="7" height="5" rx=".8" fill="#9cc5de" stroke="#4f86ab" stroke-width=".7"/>')
    # Strassen
    for r, main in ROADS:
        A(f'<path class="road" d="{smooth(r)}" stroke="#a98f5c" stroke-width="{4.2 if main else 3}"/>')
    for r, main in ROADS:
        A(f'<path class="road" d="{smooth(r)}" stroke="#d9c38e" stroke-width="{2.6 if main else 1.6}"/>')
    # Bruecken der Landstrassen
    for bx, by, ang in [(668, 1478, -30), (232, 1640, 8)]:
        A(f'<rect x="{bx-6}" y="{by-2.2}" width="12" height="4.4" fill="#8a6a45" stroke="#2d2114" stroke-width=".6" transform="rotate({ang} {bx} {by})"/>')
    # Wald
    A(''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#7f9a55" stroke="#4f6a35" stroke-width=".7"/>' for x, y, r in trees))
    # Berge
    allm = [(x, y, w, '#9a968f') for x, y, w in cl] + [(x, y, w, '#b5aa98') for x, y, w in mts]
    for x, y, w, f in sorted(allm, key=lambda m: m[1]): A(mountain(x, y, w, f))
    # Doerfer
    A(''.join(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#b5856a" stroke="#4a3826" stroke-width=".35" transform="rotate({r:.0f} {x:.1f} {y:.1f})"/>' for x, y, w, h, r in houses))
    # Stadtskizzen
    for name, e in EMB.items():
        A(f'<g class="emb" data-c="{name}" transform="translate({e["origin"][0]:.2f},{e["origin"][1]:.2f}) scale({e["s"]:.6f})" clip-path="url(#embclip)">{embs[name]}</g>')
    # Beschriftung
    def T(cls, x, y, s, extra=''): A(f'<text class="lb {cls}" x="{x:.0f}" y="{y:.0f}" {extra}>{s}</text>')
    def TP(cls, ref, s, dy=-5): A(f'<text class="lb {cls}" dy="{dy}"><textPath href="#{ref}" startOffset="50%">{s}</textPath></text>')
    A('<g class="labels">')
    dc = EMB['dunmar']['center']; rr = EMB['rabenwacht']['rect']
    T('city far', dc[0]+12, dc[1]-72, 'DUNMAR'); T('csub far', dc[0]+12, dc[1]-52, 'Hauptstadt von Nordgar')
    T('city far', rr[0]+rr[2]/2-105, rr[1]-34, 'RABENWACHT'); T('csub far', rr[0]+rr[2]/2-105, rr[1]-14, 'Burg und Stadt')
    hr = EMB['vellamar']['rect']
    T('city far', hr[0]-70, hr[1]-34, NAME_STADT.upper()); T('csub far', hr[0]-70, hr[1]-14, NAME_STADT_SUB)
    T('land', 1745, 365, 'STURMGEBIET', 'style="fill:#26323f;stroke:#dfe7ee"')
    T('land', 845, 150, 'FELSENPASS'); T('land', 1180, 1900, 'SÜDBERGE')
    TP('wat', 'tp-g1', 'GRAUACH', -7); TP('wat', 'tp-g2', 'GRAUACH', -9)
    T('wat s far', LAKE_C[0]-36, LAKE_C[1]+52, NAME_SEE, 'style="text-anchor:end"'); T('wat s far', hr[0]+hr[2]-22, hr[1]+hr[3]-38, NAME_UMFAHRUNG, 'style="text-anchor:start"')
    TP('wat s', 'tp-y', NAME_WASSERWEG, -5)
    T('wat s', 1482, 676, 'Sturmklamm')
    TP('rd', 'tp-r', 'Landstrasse', 14); TP('rd', 'tp-p', 'Passstrasse', -5)
    T('out', 14, 1588, '← nach Dhurgan'); T('out', 512, 1978, '↓ Lichtpass, nach Sildoras'); T('out', 928, 34, '↑ nach Veldaren', 'style="text-anchor:end"')
    A('</g>')
    A('</g>')
    if with_legend:
        LX = 2080
        A(f'<rect x="2050" y="0" width="650" height="{MH}" fill="#ead9ae"/><rect x="2062" y="30" width="610" height="1940" rx="14" fill="#f3e6c4" stroke="#2d2114" stroke-width="3"/>')
        A(f'<text x="{LX}" y="104" font-size="56" font-weight="bold" fill="#2d2114">Nordgar</text>')
        A(f'<text x="{LX}" y="146" font-size="25" font-style="italic" fill="#4a3a22">Vom Felsenpass bis Dunmar · Skizze von oben</text>')
        A(f'<g transform="translate(2590,250)"><circle r="56" fill="#efe2bf" stroke="#2d2114" stroke-width="3"/><path d="M0,-46 L12,0 L0,46 L-12,0 Z" fill="#2d2114"/><path d="M0,-46 L12,0 L-12,0 Z" fill="#8a2d21"/><text y="-64" text-anchor="middle" font-size="28" font-weight="bold">N</text></g>')
        y = 230
        def L(sym, txt, sub=None):
            nonlocal y
            A(sym.replace('YY', str(y-8))); A(f'<text x="{LX+70}" y="{y}" font-size="26" fill="#2d2114">{txt}</text>')
            if sub: A(f'<text x="{LX+70}" y="{y+26}" font-size="20" font-style="italic" fill="#4a3a22">{sub}</text>'); y += 24
            y += 48
        dot = lambda c: f'<rect x="{LX+14}" y="YY" width="26" height="20" fill="{c}" stroke="#2d2114" stroke-width="1.5" transform="translate(0,-10)"/>'
        L(dot('#7a3b2e'), 'Rabenwacht', 'Burg und Flussstadt am Felsenpass')
        L(dot('#8fa3b5'), NAME_STADT, 'Stadt am Wasser, über die Flussarme gebaut')
        L(dot('#c98d5e'), 'Dunmar', 'Hauptstadt von Nordgar')
        y += 14
        ln = lambda c1, c2, w: f'<line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="{c1}" stroke-width="{w+4}"/><line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="{c2}" stroke-width="{w}"/>'
        L(ln('#4f86ab', '#9cc5de', 12), 'Grauach', 'kommt aus dem Sturmgebiet')
        L(ln('#4f86ab', '#9cc5de', 5), NAME_WASSERWEG, 'Kanal vom Ondrasee nach Dunmar')
        L(f'<ellipse cx="{LX+28}" cy="YY" rx="24" ry="13" fill="#9cc5de" stroke="#4f86ab" stroke-width="2"/>', NAME_SEE)
        L(ln('#a98f5c', '#d9c38e', 6), 'Landstrasse')
        L(f'<rect x="{LX+12}" y="YY" width="32" height="12" fill="#8a6a45" stroke="#2d2114" stroke-width="1.5" transform="translate(0,-6)"/>', 'Brücke')
        L(f'<g transform="translate({LX+28},YY) scale(.62)">{mountain(0, 26, 70)}</g>', 'Berge')
        L(f'<rect x="{LX+4}" y="YY" width="48" height="26" fill="#aebfcd" stroke="#55606e" stroke-width="2" transform="translate(0,-13)"/>', 'Sturmgebiet')
        L(f'<circle cx="{LX+18}" cy="YY" r="9" fill="#7f9a55" stroke="#4f6a35" stroke-width="1.5"/><circle cx="{LX+36}" cy="YY" r="9" fill="#7f9a55" stroke="#4f6a35" stroke-width="1.5"/>', 'Wald')
        L(f'<rect x="{LX+8}" y="YY" width="40" height="24" rx="3" fill="#dccf8d" stroke="#9a8a52" stroke-width="1.5" stroke-dasharray="5 4" transform="translate(0,-12)"/>', 'Felder')
        L(f'<rect x="{LX+14}" y="YY" width="9" height="7" fill="#b5856a" stroke="#4a3826"/><rect x="{LX+28}" y="YY" width="9" height="7" fill="#b5856a" stroke="#4a3826" transform="translate(0,-8)"/>', 'Dorf, Höfe (ohne Namen)')
        y += 20
        A(f'<line x1="{LX}" y1="{y-30}" x2="2650" y2="{y-30}" stroke="#2d2114" stroke-width="1.5"/>')
        A(f'<text x="{LX}" y="{y+6}" font-size="24" font-weight="bold" fill="#2d2114">Wege (Vorschlag)</text>'); y += 40
        for a, b in DIST:
            A(f'<text x="{LX}" y="{y}" font-size="22" fill="#2d2114">{a}</text><text x="2650" y="{y}" font-size="22" text-anchor="end" fill="#2d2114">{b}</text>'); y += 32
        y += 14
        for t in ['Entwurf. Die Städte sind massstäblich eingesetzt.', 'Massstab und Wege sind Vorschläge.']:
            A(f'<text x="{LX}" y="{y}" font-size="21" font-style="italic" fill="#4a3a22">{t}</text>'); y += 28
        # Massstab
        bx, by = 1540, 1950; bl = 5000/M
        A(f'<rect x="{bx}" y="{by}" width="{bl}" height="10" fill="#fff" stroke="#2d2114" stroke-width="2"/><rect x="{bx}" y="{by}" width="{bl/2}" height="10" fill="#2d2114"/><text x="{bx+bl/2}" y="{by-10}" font-size="24" text-anchor="middle" style="paint-order:stroke;stroke:#f3e6c4;stroke-width:6px" fill="#2d2114">5 km (3 Meilen)</text>')
    A('</svg>')
    return "\n".join(o)

L_ROAD = km(length(ROAD_MAIN)); L_PASS = km(length(ROAD_PASS))
L_RIV1 = km(length(GRAUACH1[8:])); L_Y = km(length(YSRA))
L_RH = km(length(ROAD_MAIN[14:])); L_HD = km(length(ROAD_MAIN[:12]))
def r5(v): return f"{round(v*2)/2:g}".replace('.', ',')
DIST = [
 ('Dunmar – Rabenwacht, Landstrasse', f'{round(L_ROAD)} km'),
 ('Dunmar – '+NAME_STADT+', Landstrasse', f'{round(L_HD)} km'),
 (NAME_STADT+' – Rabenwacht, Landstrasse', f'{round(L_RH)} km'),
 ('Rabenwacht – Felsenpass', f'{round(L_PASS)} km'),
 ('Rabenwacht – '+NAME_STADT+', auf der Grauach', f'{round(L_RIV1)} km'),
 (NAME_STADT+' – Dunmar, auf der '+NAME_WASSERWEG, f'{round(L_Y)} km'),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, 'Gesamtkarte-Skizze.svg'), 'w', encoding='utf-8').write(build(True))
    svg = build(False)
    places = dict(
        dunmar=dict(bbox=[round(v, 1) for v in EMB['dunmar']['rect']]),
        rabenwacht=dict(bbox=[round(v, 1) for v in EMB['rabenwacht']['rect']]),
        wasserstadt=dict(bbox=[round(v, 1) for v in EMB['vellamar']['rect']]),
        see=dict(bbox=[768, 1062, 62, 50]),
        umfahrung=dict(bbox=[826, 1016, 54, 80]),
        wasserweg=dict(bbox=[580, 1090, 260, 540]),
        grauach=dict(bbox=[640, 480, 1000, 700]),
        felsenpass=dict(bbox=[760, 0, 420, 420]),
        sturm=dict(bbox=[1150, 0, 850, 850]),
    )
    data = dict(places=places, dist=DIST, breite=f'{round(MW*M/1000)} km', see='rund 600 m lang und 450 m breit', names=dict(stadt=NAME_STADT, stadtsub=NAME_STADT_SUB, see=NAME_SEE, umfahrung=NAME_UMFAHRUNG, wasserweg=NAME_WASSERWEG))
    tpl = open(os.path.join(HERE, 'karte-vorlage.html'), encoding='utf-8').read()
    html = tpl.replace('<!--MAP-->', svg).replace('/*DATA*/', json.dumps(data, ensure_ascii=False))
    open(os.path.join(OUT, 'Gesamtkarte-anklickbar.html'), 'w', encoding='utf-8').write(html)
    print('ok', len(html), DIST)
