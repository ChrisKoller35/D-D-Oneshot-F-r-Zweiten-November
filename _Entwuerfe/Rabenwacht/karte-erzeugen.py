#!/usr/bin/env python3
# Baut die Kartenseite von Rabenwacht mit dem Knopf «Namen ausblenden» (Viertel, Vorstädte und Burg bleiben stehen).
# Aufruf: python3 -I karte-erzeugen.py Rabenwacht-Skizze-von-oben.svg karte-vorlage.html aus/index.html
# Die Skizze muss die Gruppen class="namen", class="bleibt" und class="legende" enthalten (schreibt skizze-erzeugen.py).
import re, sys
svg_path, tpl_path, out_path = sys.argv[1:4]
s = open(svg_path, encoding='utf-8').read()
s = re.sub(r'<metadata>.*?</metadata>', '', s, flags=re.S)
s = s[s.index('<svg'):]
assert all(f'<g class="{c}">' in s for c in ('namen','bleibt','legende')), 'Gruppen namen/bleibt/legende fehlen in der Skizze'
head = s[:s.index('>')+1]
m = re.search(r'font-family="([^"]+)"', head)
root = ('<svg xmlns="http://www.w3.org/2000/svg" id="map" role="img" '
        'aria-label="Rabenwacht, Skizze von oben" viewBox="0 0 2700 2000" '
        f'font-family="{m.group(1)}">')
s = root + s[len(head):]
t = open(tpl_path, encoding='utf-8').read()
assert t.count('<!--MAP-->') == 1
open(out_path, 'w', encoding='utf-8').write(t.replace('<!--MAP-->', s))
print('geschrieben:', out_path, len(s)//1024, 'KB Karte')
