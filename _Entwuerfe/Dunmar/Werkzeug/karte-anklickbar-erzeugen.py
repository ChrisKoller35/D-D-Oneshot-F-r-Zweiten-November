import json, math, re
src=open('gen.py',encoding='utf-8').read()
def rep(a,b):
    global src
    if a not in src and b in src: return
    assert a in src, a
    src=src.replace(a,b,1)
rep("W,H=2700,2000","W,H=2050,2000")
# temple moved off the rock, Tempelhof and garden shifted
rep("'Tempelhof':(1180,1400,56,56)","'Tempelhof':(1120,1405,56,56)")
rep("7:(1245,1395,50,62)","7:(1182,1398,52,64)")
rep("gardens=[(1210,1490,90,36),(1190,1232,60,30)]","gardens=[(1130,1476,90,34),(1190,1232,60,30)]")
rep("[(1143,1356),(1160,1400),(1180,1428)]","[(1143,1356),(1148,1380),(1148,1405)]")
rep("T('sq',1208,1478,'Glockenhof')","T('sq',1148,1398,'Glockenhof')")
rep("T('sq',1000,1016,'Ährenmarkt')","T('sq',1000,948,'Ährenmarkt')")
rep("T('dist',1085,1500,'SIL ATHAR')","T('dist',1010,1440,'SIL ATHAR')")
# extra reserved rects for the detail layer
rep("def blocked(p,s):","def blocked(p,s):\n    for r in EXTRA:\n        if in_rect(p,r,s/2+3): return True")
# no overview badges, no legend panel
rep("def badge(n,x,y):\n","def badge(n,x,y):\n    return\n")
i=src.index("# ---- legend panel ----"); j=src.index("A('</svg>')")
src=src[:i]+src[j:]
rep("A('</svg>')\nopen(OUT,'w').write(\"\\n\".join(o))","")
rep("KRIEG='krieg' in sys.argv[1:]","KRIEG=True")
rep('font-family="Liberation Serif, DejaVu Serif, serif"','id="map" role="img" aria-label="Karte von Dunmar" font-family="Alegreya, Liberation Serif, DejaVu Serif, Georgia, serif"')
rep('<g transform="translate(1900,170)">','<g transform="translate(1900,150)">')
rep('<text class="out" x="1820" y="560"','<text class="out" x="1820" y="560"') if False else None

# ---------------- district data ----------------
# item: n auto; name; text; pos (x,y) badge; rect (x,y,w,h) new building or None; kind; lab: side r/l/t/b
def it(name,text,pos,rect=None,kind='g',lab='r',shape=None):
    return dict(name=name,text=text,pos=pos,rect=rect,kind=kind,lab=lab,shape=shape)
D=[
 dict(id='tausendwagen',name='Kar Thoren',lage='Norden, am Eisenmaul',geb=260,ew="1'600",bbox=(700,370,620,470),
  wer='Fuhrleute, Wirte, Soldaten, Speicherknechte',
  bild='Grosse Höfe, Speicher, Ställe, Herbergen. Laut, staubig, immer Wagen. Im Volk heisst das Viertel darum «Tausendwagen». Hier kommt an, wer von Norden in die Stadt will.',
  items=[
   it('Eisenmaul','Haupttor mit zwei Türmen und Zugbrücke. Das Fallgitter mit den Eisenspitzen hat ihm den Namen gegeben. Seit dem Sommer russgeschwärzt, ein Torflügel ist neu. Torhauptfrau Signe Kaelbrand.',(1000,400),kind='t',lab='b'),
   it('Zollhaus','Zwei Zöllner nehmen den Torzoll ein: 1 Kupfermünze pro Person, 1 Silbermünze pro Wagen.',(950,432),(940,424,20,14),'g','l'),
   it('Wagenrast','Sammelplatz für Wagen und Truppen, 60 × 60 m (200 × 200 Fuss).',(1000,493),kind='p',lab='t'),
   it('Eisenkaserne und Zeughaus','Unterkunft der Stadtwache für 200 Mann und das Waffenlager der Stadt. Das Zeughaus ist halb leer. Stadthauptmann Gaeric Holvane.',(1083,484),lab='t'),
   it('Übungshof','Gestampfter Sand, 60 × 30 m (200 × 100 Fuss). Hier üben Stadtwache, Bürgerwehr und Kadetten.',(1083,522),kind='p',lab='b'),
   it('Militärakademie Ordaris','Offiziersschule des Heeres, ein Geviert um einen Fechthof. Vor dem Krieg 120 Kadetten, heute 35: Die älteren Jahrgänge sind als junge Offiziere an der Front. Akademiemeister Eskild Morrowen.',(1163,499),lab='b'),
   it('Die Sieben Speicher','Sieben Steinspeicher der Krone. Der Kornvorrat für Notzeiten, bewacht bei Tag und Nacht. Kornmeisterin Rosa Vollkorb.',(871,493),lab='t'),
   it('«Zum Schlafenden Greif»','Grosse Herberge für Fuhrleute und Soldaten. Wirtin Wilmara Dorn. Kammer 5 SM, Schlafsaal 5 KM.',(912,539),(912,528,40,22),'s','l'),
   it('Bäckerei «Zum Warmen Laib»','Steht leer. Der Bäcker ist im Sommer auf der Mauer gefallen. Die Gilde sucht jemanden, der sie übernimmt.',(960,566),(960,550,22,16),'s','l'),
   it('«Kolks Kontor»','Ausrüster: Seile, Laternen, Zelte, Proviant, Werkzeug. Henrike Kolk.',(1046,566),(1046,550,26,18),'s','r'),
   it('Stall und Fuhrhof Lorne','Pferde, Maultiere und Wagen zu mieten oder zu kaufen. Tjarek Lorne, Gildemeister der Fuhrleute.',(1100,436),(1052,424,40,22),'s','r'),
   it('Riss in der Nordmauer','Neben dem Eisenmaul, erst mit Balken gestützt. Mauermeister Korgan Breitfuss bekommt kein Geld dafür.',(1128,417),kind='o',lab='r'),
   it('Ballisten','8 Ballisten aus Dhurgan auf den sechs Türmen links und rechts des Eisenmauls. Die Schmiedegilde bedient sie.',(851,419),kind='o',lab='l'),
   it('Fuhrhöfe und Herbergen','Entlang des Königswegs: Höfe mit Ställen, Wagenschuppen und billigen Schlafstellen.',(905,640),kind='o',lab='l'),
  ]),
 dict(id='goldwaage',name='Meravell',lage='Mitte der Stadt',geb=330,ew="2'300",bbox=(790,750,430,430),
  wer='Händler, Ratsfamilien, Gildemeister',
  bild='Hohe Fachwerkhäuser mit Läden im Erdgeschoss, Laubengänge um den Ährenmarkt. Im Volk heisst das Viertel «die Goldwaage», nach der Stadtwaage. Hier treffen sich die vier Hauptstrassen.',
  items=[
   it('Ährenmarkt','Der grosse Marktplatz, 90 × 60 m (300 × 200 Fuss). Markt an drei Tagen der Woche.',(1040,940),kind='p',lab='r'),
   it('Ährenbrunnen','Der Brunnen in der Mitte des Ährenmarkts.',(1000,972),kind='o',lab='r',shape='well'),
   it('Waaghaus','Das Rathaus: Sitz von Bürgermeister Osric Weyland und dem Rat der Zwölf. Im Erdgeschoss die Stadtwaage.',(990,901),lab='t'),
   it('Pfeilerhalle','Lange Halle auf Steinpfeilern. Hier wird das Korn gehandelt und der Preis mit Kreide angeschlagen.',(1079,960),lab='r'),
   it('Die Sechs Zeichen','Die Häuser der sechs grossen Gilden, jedes mit seinem Zeichen über der Tür.',(918,940),lab='l'),
   it('«Zum Goldenen Pflug»','Das beste Gasthaus der Stadt. Wirt Brunor Hale. Zimmer 2 GM.',(1058,1015),(1024,1004,34,22),'s','r'),
   it('Apotheke «Zur Grünen Phiole»','Heiltränke, Gegengifte, Kräuter, Salben. Nessa Wermut. Heiltränke kosten zurzeit das Doppelte.',(922,902),(922,893,26,18),'s','l'),
   it('«Rovanes Backstube»','Die grösste Bäckerei der Stadt. Hildre Rovane, Gildemeisterin der Bäcker.',(1056,902),(1030,893,26,18),'s','r'),
   it('Kurzwarenstand Vink','Bänder, Knöpfe, Nadeln. Mara Vink steht an jedem Markttag neben dem Ährenbrunnen.',(958,985),(952,980,12,9),'s','b'),
   it('«Feder und Kompass»','Landkarten, Bücher, Stadtpläne. Lennart Quill, Stadtschreiber und Kartenmacher.',(846,984),(846,976,24,16),'s','l'),
   it('«Weyland Tuche»','Tuch, Seide aus dem Süden, Schneiderstube. Sanna Weyland, Tochter des Bürgermeisters.',(1046,1071),(1020,1062,26,18),'s','r'),
   it('Die Federschule','Stadtschule für Lesen, Schreiben und Rechnen. Zwei Lehrer, 80 Kinder.',(907,1043),lab='l'),
  ]),
 dict(id='dhur-baran',name='Dhur Baran',lage='Westen, am Ambosstor',geb=240,ew="1'500",bbox=(385,700,440,560),
  wer='Zwerge aus Dhurgan, Steinmetze, Geldwechsler',
  bild='Niedrige Steinhäuser mit dicken Mauern und tiefen Kellern, kaum Holz. Der Name ist Zwergisch. Die Gassen laufen gerade und im rechten Winkel.',
  items=[
   it('Ambosstor','Von Zwergen gebaut, niedriger und dicker als die anderen Tore. Führt nach Dhurgan.',(400,1000),kind='t',lab='r'),
   it('Ambossplatz','Gepflastert mit grauen Platten, in der Mitte ein Amboss aus Stein. 30 × 30 m (100 × 100 Fuss).',(605,968),kind='p',lab='t'),
   it('Kontor Dhurgan','Gesandtschaft und Bank der Zwerge. Der Tresor liegt drei Stockwerke unter der Erde. Gesandter Hergrim Eisenzahn.',(559,952),lab='l'),
   it('«Hammer und Humpen»','Zwergenschenke mit niedrigen Decken und starkem Dunkelbier. Wirtin Hulda Fassbinder, Viertelmeisterin.',(658,946),(630,936,28,20),'s','r'),
   it('Goldschmied Feinhammer','Schmuck, Edelsteine, Siegelringe. Durak Feinhammer schätzt den Wert von Fundstücken.',(610,1005),(588,997,22,16),'s','r'),
   it('Rüstungen «Kettenwirk»','Kettenhemden, Schuppenpanzer, Schilde. Brunhild Kettenwirk passt jede Rüstung in einem Tag an.',(520,1020),(520,1011,26,18),'s','l'),
   it('Steinmetzhof Breitfuss','Werkhof von Mauermeister Korgan Breitfuss. Von hier aus werden Mauern und Türme geflickt.',(470,872),(470,860,34,24),'s','l'),
   it('Tiefe Keller','Unter fast jedem Haus liegen zwei oder drei Kellergeschosse. Viele sind miteinander verbunden.',(650,1110),kind='o',lab='r'),
  ]),
 dict(id='raederwerk',name='Ys Tharen',lage='Osten, an der Ysra',geb=380,ew="2'300",bbox=(1180,500,450,760),
  wer='Handwerker: Schmiede, Müller, Weber, Färber, Gerber',
  bild='Werkstätten zum Bach hin, Rauch, Hämmern, Wasserräder. Im Volk heisst das Viertel «das Räderwerk». Am unteren Bach stinkt es nach Gerberlohe.',
  items=[
   it('Oberes Gitter','Hier kommt die Ysra unter der Ringmauer in die Stadt. Gitter aus Zwergeneisen, jeden Abend geprüft.',(1580,1155),kind='t',lab='l'),
   it('Erstes Rad','Die erste der vier Mühlen an der Ysra.',(1536,1090),lab='r'),
   it('Mahlrad','Mahlt das Brotkorn der Stadt.',(1474,983),lab='r'),
   it('Walkrad','Hier wird das Tuch der Weber gewalkt.',(1439,848),lab='r'),
   it('Hammerrad','Treibt die schweren Hämmer der Schmiede an.',(1426,733),lab='r'),
   it('Weisse Wiese','Wiese an der Ysra, 120 × 60 m (400 × 200 Fuss). Die Weber bleichen hier ihr Leinen.',(1520,921),kind='p',lab='b'),
   it('Spital','Krankenhaus des Tempels mit 60 Betten, zurzeit mit über 150 Kranken belegt. Spitalmeister Bruder Enno.',(1317,1005),lab='b'),
   it('Waffenschmiede «Thorneval und Söhne»','Die grösste Schmiede der Stadt mit sechs Feuern, in der Funkengasse. Varrek Thorneval, Gildemeister der Schmiede.',(1320,916),(1320,905,34,22),'s','l'),
   it('Bogner Eschar','Langbögen, Kurzbögen, Armbrüste, Pfeile. Alwyn Eschar. Pfeile sind knapp.',(1250,1048),(1250,1040,22,16),'s','l'),
   it('Färbereien','Bottiche am Bach. Unterhalb davon ist das Wasser blau, rot oder gelb. Irmelle Blauhand, Gildemeisterin.',(1462,872),(1440,864,22,16),'s','r'),
   it('Gerbereien','Am unteren Bach, kurz bevor er die Stadt verlässt. Kunar Lohe, Gildemeister der Gerber.',(1430,630),(1406,622,24,16),'s','t'),
   it('Henkerspforte','Kleine Pforte in den Galgengrund, nur für Fussgänger und Handkarren.',(1485,647),kind='t',lab='b'),
   it('Unteres Gitter','Hier verlässt die Ysra die Stadt.',(1369,527),kind='t',lab='r'),
   it('Glockenpforte','Schmale Pforte durch die Alte Mauer zum Haupttempel.',(1290,1218),kind='t',lab='t'),
  ]),
 dict(id='giebelgeflecht',name='Die Skerra',lage='Nordosten, zwischen Kar Thoren und Ys Tharen',geb=420,ew="3'000",bbox=(1040,500,380,420),
  wer='Tagelöhner, Gesellen, Wäscherinnen, Dienstleute',
  bild='Die engsten Gassen der Stadt, 1,5 m (5 Fuss) breit. Schmale Holzhäuser mit vier Stockwerken, deren Giebel sich über der Gasse fast berühren. Einfache Leute, aber kein Elendsviertel. Im Volk heisst das Viertel «das Giebelgeflecht», kurz «das Geflecht». Wer sich auskennt, kommt über Dächer und Hinterhöfe schneller voran.',
  items=[
   it('Klarer Brunnen','Der einzige offene Fleck in der Skerra, mit dem grossen Brunnen des Viertels.',(1245,675),kind='p',lab='t'),
   it('«Die Blinde Laterne»','Kellerkneipe ohne Schild, Treffpunkt des Nachtkontors. Wirt Harm Einauge. Wer das Nachtkontor sprechen will, bestellt «ein Bier ohne Schaum».',(1280,699),(1262,692,18,14),'s','r'),
   it('Pfandhaus Karth','Oswyn Karth kauft und beleiht alles und fragt nichts.',(1170,647),(1170,640,18,14),'s','l'),
   it('Abwasserkanal','Gemauerter Kanal unter der Erde, vom Ährenmarkt zum Unteren Gitter. Auf der Karte gestrichelt.',(1215,740),kind='o',lab='l'),
   it('Dachwege','Bretter und Leitern von Dach zu Dach. Die Stadtwache kommt hier oben nicht hin.',(1150,820),kind='o',lab='r'),
  ]),
 dict(id='morgenglanz',name='Solenne',lage='Südwesten, an der Lichtpforte',geb=240,ew="1'600",bbox=(520,1080,450,520),
  wer='Händler mit Waren aus dem Süden, Tuchhändler, Halblinge, Wirte',
  bild='Helle Häuser, Gewölbekeller, Lauben, Blumenkästen. Das fröhlichste Viertel der Stadt. Im Volk heisst es «Morgenglanz».',
  items=[
   it('Lichtpforte','Das schönste Tor, mit hellem Stein verkleidet. Führt über den Lichtpass nach Sildoras.',(576,1424),kind='t',lab='r'),
   it('Platz der Messingsonne','Markt für Waren aus dem Süden, mit Lauben und einem Brunnen mit einer Sonnenscheibe aus Messing. 45 × 30 m (150 × 100 Fuss).',(728,1269),kind='p',lab='t'),
   it('«Zum Letzten Licht»','Schenke in einem Gewölbekeller. Wirt Matteo Serra aus Sildoras. Treffpunkt der jungen Adligen und der Aschenbanner.',(788,1271),(762,1262,26,18),'s','r'),
   it('Badehaus «Zur Warmen Wanne»','Baden, Rasieren, Zähne ziehen. Bader Egbert Schaum. Hier erfährt man jedes Gerücht.',(664,1317),lab='b'),
   it('«Vollkorbs Topf»','Garküche in der Kesselgasse. Pip Vollkorb. Das beste Essen der Stadt für 8 Kupfermünzen.',(820,1337),(800,1330,20,14),'s','r'),
   it('Warenlager','Gewölbekeller der Händler, voll mit Waren aus dem Süden.',(640,1231),(640,1220,34,22),'s','l'),
   it('Gemüsegärten','Schmale Gartenstreifen an der Mauergasse: Kohl, Rüben, Hühner.',(715,1487),(690,1479,50,16),'gr','r'),
  ]),
 dict(id='silberhang',name='Sil Athar',lage='Süden, hinter der Alten Mauer',geb=130,ew="900",bbox=(800,1180,520,440),
  wer='Adel, hohe Beamte, Priester, reiche Kornhändler',
  bild='Breite, ruhige Strassen, Steinhäuser mit Innenhöfen, Gärten hinter Mauern. Im Volk heisst das Viertel «der Silberhang». Bewaffnet kommt man nur mit Erlaubnis herein.',
  items=[
   it('Silbertor','Tor durch die Alte Mauer. Steht tagsüber offen. Wer bewaffnet ist, wird gefragt, wohin er will.',(1015,1272),kind='t',lab='l'),
   it('Das Siegelhaus','Die Kanzlei: Schreibstuben der Krone, Siegel, Steuerlisten, das Archiv des Reiches. Kanzler Edric Morvain.',(1115,1277),lab='t'),
   it('Schwurplatz','Hier werden Erlasse verlesen und Truppen verabschiedet. 60 × 45 m (200 × 150 Fuss).',(1143,1328),kind='p',lab='b'),
   it('Das Schwarze Haus','Die Vogtei: Gericht von Stadtvogt Gerwyn Asmarel. Im Keller der Kerker, den alle «das Loch» nennen.',(1208,1320),lab='t'),
   it('Der Silberschlag','Die Münze der Krone. Hier werden Nordgars Münzen geprägt. Münzmeisterin Dagna Silberhand.',(1032,1362),lab='l'),
   it('«Das Tintenfass»','Schriftrollen, Tinte, Zauberzutaten. Ysolde Varn, Grossnichte der Hofmagierin.',(1074,1298),(1064,1284,20,14),'s','b'),
   it('Glockenhof','Vorhof des Haupttempels. Seit dem Sommer steht hier die Suppenküche für die Flüchtlinge.',(1148,1433),kind='p',lab='l'),
   it('Haupttempel','Der grösste Tempel der Stadt, sein Glockenturm schlägt die Stunden. Hohepriesterin Mutter Aldessa Vyr.',(1208,1430),lab='r'),
   it('Tempelgarten','Kräuter- und Obstgarten. Die Priester ziehen hier die Heilkräuter für das Spital.',(1175,1493),kind='p',lab='b'),
   it('Der Lanzenhof','Gesandtschaft von Sildoras. Weisser Stein, eine Laube im Hof. Gesandte Livia Marenne.',(948,1468),lab='l'),
   it('Stadthof Aschavar','Gemieteter Hof von Graf Leoric Aschavar, Sprecher der Aschenbanner, mit 30 Gefolgsleuten.',(1000,1538),(983,1525,34,26),'s','l'),
   it('Stadthof Orrowain','Haus von Lady Seraphine Orrowain. Die besten Abendessen in Sil Athar.',(1075,1530),(1055,1516,40,28),'s','r'),
   it('Zisternen','Zwei grosse Wasserspeicher unter der Erde, mit alten Gängen. Auf der Karte gestrichelt.',(1050,1400),kind='o',lab='l'),
   it('Rampe nach Halvareth','Der einzige Zugang zur Burg.',(1245,1348),kind='o',lab='b'),
  ]),
 dict(id='halvareth',name='Halvareth',lage='Südosten, auf dem Grauzahn',geb=25,ew="300",bbox=(1220,1160,420,450),
  wer='König, Hof, Blaue Garde, Dienerschaft',
  bild='Die Burg des Königs. Grauer Stein, Schieferdächer, Wind. Der Fels liegt 20 m (65 Fuss) über Sil Athar. Von hier sieht man über die ganze Stadt bis zum Wendefeld.',
  items=[
   it('Torhaus','Ein einziger Zugang über die Rampe vom Schwurplatz. Hauptfrau Yrsa Halvard und die Blaue Garde.',(1304,1373),kind='t',lab='l'),
   it('Palas','Thronsaal und Ratskammer von König Haldor. Darunter die Schatzkammer.',(1422,1341),lab='t'),
   it('Wohnturm','Die Gemächer des Königs.',(1415,1390),lab='l'),
   it('Kapelle','Die Burgkapelle.',(1478,1382),(1468,1368,20,28),'g','r'),
   it('Der Graue Turm','Bergfried, 30 m (100 Fuss) hoch, das älteste Gebäude der Stadt. Unten das Gefängnis für Gefangene der Krone.',(1457,1442),lab='b'),
   it('Greifenturm','Horst der Greifenstaffel mit offener Plattform. Zurzeit leer, die Greifen sind beim Heer.',(1478,1300),lab='r'),
   it('Kaserne der Blauen Garde','Unterkunft für 60 Gardisten, zurzeit 40.',(1370,1423),lab='b'),
   it('Königsgarten','Terrassengarten mit Obstbäumen, Rosen und einem Teich. Nur für den Hof.',(1342,1354),kind='p',lab='t'),
  ]),
 dict(id='brandstatt',name='Brandstatt und Wendefeld',lage='Vor dem Eisenmaul',geb=30,ew="2'000 Flüchtlinge",bbox=(380,40,960,380),vor=True,
  wer='Flüchtlinge aus dem verbrannten Land',
  bild='Die frühere Nordvorstadt. Im Sommer von der Horde niedergebrannt: 230 von 260 Häusern. Zwischen den Ruinen steht die Zeltstadt.',
  items=[
   it('Ruinen der Nordvorstadt','Schwarze Mauerreste und verkohlte Balken.',(850,300),kind='o',lab='l'),
   it('Zeltstadt','Hunderte Zelte der Flüchtlinge. Für sie spricht Dorfälteste Marit Ohlen.',(1150,235),kind='o',lab='r'),
   it('Wendefeld','Früher Festwiese und Schützenplatz. Hier hielt das Heer Nordgars im Sommer zum ersten Mal stand. Seit sich hier der Krieg gewendet hat, heisst die Wiese so.',(560,250),kind='p',lab='b'),
   it('Strasse nach Burg Rabenwacht','Führt nach Norden ins ganze Land.',(1000,90),kind='o',lab='r'),
  ]),
 dict(id='hufgrund',name='Hufgrund',lage='Vor dem Ambosstor',geb=60,ew="400",bbox=(100,700,330,640),vor=True,
  wer='Bauern, Viehhändler',
  bild='Bauernhöfe, Weiden und der Viehmarkt. Hier liegt auch der Friedhof der Stadt.',
  items=[
   it('Viehmarkt','Eingezäunter Platz für Rinder, Schafe und Pferde.',(250,800),kind='p',lab='b'),
   it('Bauernhöfe','Höfe entlang der Strasse nach Dhurgan.',(210,1010),kind='o',lab='b'),
   it('Steinlager der Zwerge','Rohe Blöcke aus den Brüchen im Westen, bevor sie in die Stadt kommen.',(345,950),(330,940,30,20),'s','t'),
   it('Stiller Acker','Der Friedhof. Seit dem Sommer um ein ganzes Feld gewachsen.',(235,1217),kind='p',lab='t'),
  ]),
 dict(id='spaeteinkehr',name='Späteinkehr',lage='Vor der Lichtpforte',geb=120,ew="800",bbox=(260,1420,420,500),vor=True,
  wer='Fuhrleute, Wirte, Händler',
  bild='Häuser entlang des Glanzwegs. Hier übernachten Händler, die abends zu spät ans Tor kommen.',
  items=[
   it('Fuhrhöfe','Ställe und Wagenschuppen für die Züge über den Lichtpass.',(525,1528),(510,1518,30,20),'s','r'),
   it('Warenlager','Lagerhäuser für Waren aus dem Süden, die noch verzollt werden müssen.',(385,1610),(370,1600,30,20),'s','l'),
   it('Herbergen','Einfache Gasthäuser für Händler und Fuhrleute.',(500,1730),(486,1721,28,18),'s','r'),
   it('Strasse zum Lichtpass','Führt durch die Südberge nach Sildoras.',(530,1860),kind='o',lab='r'),
  ]),
 dict(id='galgengrund',name='Galgengrund',lage='Vor der Henkerspforte',geb=40,ew="250",bbox=(1380,200,520,500),vor=True,
  wer='Gerber, Abdecker, der Henker',
  bild='Was die Stadt nicht riechen und nicht sehen will, liegt hier draussen an der unteren Ysra.',
  items=[
   it('Gerbereien','Lohgruben und Trockengestelle am Bach.',(1560,470),kind='o',lab='l'),
   it('Abdecker','Verwertet tote Tiere.',(1632,408),(1620,400,24,16),'s','t'),
   it('Haus des Henkers','Meister Ansgar wohnt hier. Er ist auch der beste Knocheneinrichter der Stadt.',(1671,548),(1660,540,22,16),'s','b'),
   it('Richtplatz','Vor der Mauer, damit die Stadt es nicht sehen muss.',(1700,470),kind='p',lab='r'),
  ]),
]
EXTRA=[i['rect'] for d in D for i in d['items'] if i['rect'] and not d.get('vor')]
src=src.replace('class="lab sm" x="1000" y="418"','class="lab sm bal" x="1000" y="418"')
m=re.search(r"T\('sm',(\d+),(\d+),'Klarer Brunnen'",src); assert m; src=src.replace(m.group(0),m.group(0).replace("'sm'","'sm dup'"))
m=re.search(r"T\('sm',(\d+),(\d+),'Weisse Wiese'",src); assert m; src=src.replace(m.group(0),m.group(0).replace("'sm'","'sm dup'"))
m=re.search(r"T\('sm',(\d+),(\d+),'Silbertor'",src); assert m; src=src.replace(m.group(0),m.group(0).replace("'sm'","'sm dup'"))
m=re.search(r"T\('sm',(\d+),(\d+),'Glockenpforte'",src); assert m; src=src.replace(m.group(0),m.group(0).replace("'sm'","'sm dup'"))
m=re.search(r"T\('sm',(\d+),(\d+),'Oberes Gitter'",src); assert m; src=src.replace(m.group(0),m.group(0).replace("'sm'","'sm dup'"))
m=re.search(r"T\('sm',(\d+),(\d+),'Unteres Gitter'",src); assert m; src=src.replace(m.group(0),m.group(0).replace("'sm'","'sm dup'"))
exec(src)

# fountain on Kornmarkt, canal, cisterns (always visible, subtle)
A('<circle cx="1000" cy="972" r="6" fill="#a9cde3" stroke="#2d2114" stroke-width="2"/>')
A('<circle cx="728" cy="1269" r="5" fill="#a9cde3" stroke="#2d2114" stroke-width="2"/>')
A('<circle cx="1245" cy="675" r="4" fill="#a9cde3" stroke="#2d2114" stroke-width="1.5"/>')
A('<rect x="600" y="963" width="10" height="10" fill="#8d8474" stroke="#2d2114" stroke-width="1.5"/>')

# ---------- hit regions ----------
def hit(p):
    x,y=p
    if math.hypot(x-CX,y-CY)>R+6: return None
    if inpoly(p,rock): return None
    if inpoly(p,ober): return 'silberhang'
    if math.hypot(x-KM[0],y-KM[1])<205: return 'goldwaage'
    b=bearing(x,y)
    bx=min(brook_in,key=lambda q:abs(q[1]-y))[0]
    if b>=318 or b<20: return 'tausendwagen'
    if 20<=b<80: return 'giebelgeflecht' if (x<bx-70 or y<600 and x<bx-40) else 'raederwerk'
    if 80<=b<160: return 'raederwerk'
    if 160<=b<248: return 'morgenglanz'
    return 'dhur-baran'
S=6
paths={}
y=CY-R-6
while y<CY+R+6:
    x=CX-R-6; cur=None; x0=None
    while x<=CX+R+12:
        h=hit((x+S/2,y+S/2)) if x<CX+R+6 else None
        if h!=cur:
            if cur: paths.setdefault(cur,[]).append(f"M{x0},{y}h{x-x0}v{S+0.6}h{-(x-x0)}z")
            cur=h; x0=x
        x+=S
    y+=S
paths['halvareth']=[path(rock,True)]
paths['brandstatt']=["M400,60 H1290 V330 L1150,350 Q1000,330 850,350 L700,400 L560,470 L400,470 Z"]
paths['hufgrund']=["M110,720 H350 L330,880 L345,1000 L335,1150 L350,1330 H110 Z"]
paths['spaeteinkehr']=["M300,1500 L470,1440 L560,1470 L640,1560 L660,1900 L300,1900 Z"]
paths['galgengrund']=["M1470,560 L1420,470 L1440,260 L1860,230 L1880,620 L1560,680 Z"]
A('<g id="hits">')
for d in D:
    A(f'<path class="hit" data-d="{d["id"]}" d="{" ".join(paths[d["id"]])}"><title>{d["name"]}</title></path>')
A('</g>')

# ---------- detail layers ----------
KC={'g':'#7a3b2e','s':'#e2a93b','gr':'#9dbb74'}
for d in D:
    A(f'<g class="detail" data-d="{d["id"]}">')
    if d['id']=='giebelgeflecht':
        A('<path d="M1056,950 L1150,800 L1250,690 L1369,527" fill="none" stroke="#1f3a5f" stroke-width="3" stroke-dasharray="7 5"/>')
    if d['id']=='silberhang':
        A('<ellipse cx="1068" cy="1418" rx="24" ry="17" fill="rgba(169,205,227,.35)" stroke="#1f3a5f" stroke-width="2.5" stroke-dasharray="6 4"/><ellipse cx="1045" cy="1482" rx="22" ry="15" fill="rgba(169,205,227,.35)" stroke="#1f3a5f" stroke-width="2.5" stroke-dasharray="6 4"/>')
    for n,i in enumerate(d['items'],1):
        if i['rect']:
            x,y,w,h=i['rect']; rx=5 if i['kind']=='gr' else 0
            A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{KC[i["kind"]]}" stroke="#2d2114" stroke-width="2"/>')
    for n,i in enumerate(d['items'],1):
        x,y=i['pos']; lab=i['lab']
        dx,dy,an={'r':(13,4,'start'),'l':(-13,4,'end'),'t':(0,-13,'middle'),'b':(0,21,'middle')}[lab]
        nm=i['name'].replace('&','&amp;')
        A(f'<g class="mk" data-n="{n}" tabindex="0" role="button" aria-label="{n}: {nm}" transform="translate({x} {y})"><g class="mks"><circle r="9.5"/><text class="mn" y="4">{n}</text><text class="ml" x="{dx}" y="{dy}" text-anchor="{an}">{nm}</text></g></g>')
    A('</g>')
A('</svg>')
svg="\n".join(o)
svg=svg.replace(f'width="{W}" height="{H}" ','')
data=[{k:v for k,v in d.items() if k!='items'}|{'items':[{'name':i['name'],'text':i['text'],'kind':i['kind']} for i in d['items']]} for d in D]
tpl=open('template.html',encoding='utf-8').read()
html=tpl.replace('/*DATA*/',json.dumps(data,ensure_ascii=False)).replace('<!--MAP-->',svg)
open('web/index.html','w',encoding='utf-8').write(html)
print(len(html), counts)
