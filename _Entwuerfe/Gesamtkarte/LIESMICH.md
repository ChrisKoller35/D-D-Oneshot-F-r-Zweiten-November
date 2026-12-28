# Gesamtkarte: Rabenwacht, Stadt am Wasser, Dunmar

Entwurf vom 17.12.2026. Noch nicht im Buch, ersetzt die Nordgar-Karte im Buch nicht.

Stand 21.12.2026: Vor dem Sturmgebiet steht eine geschlossene Bergkette ohne Öffnung, die Grauach kommt bei der Sturmklamm aus den Bergen heraus. Der Durchgang des Felsenpasses liegt etwas weiter links, die Bergkette zwischen Pass und Sturmgebiet ist dicker.

Stand 23.12.2026: Die Passstrasse nach Veldaren liegt nochmals weiter links (oben bei x = 950), der Raum bis zum Sturmgebiet ist mit Bergen gefüllt. Rabenwacht – Felsenpass misst damit rund 9 km statt 8.

- `Gesamtkarte-Skizze.png` / `.svg`: Skizze von oben mit Legende.
- `Gesamtkarte-anklickbar.html`: zoombare Karte (wie die Dunmar-Karte).
- `Vorlage-Christoph-Nordgar-neue-Idee.jpg`: Christophs übermalte Nordgar-Karte, nach der die Landschaft gezeichnet ist.
- `Werkzeug/gesamtkarte-erzeugen.py` und `karte-vorlage.html`: erzeugen beides neu.

## Neu erzeugen

    python3 -I Werkzeug/gesamtkarte-erzeugen.py "<Pfad zu _Entwuerfe>" <Ausgabeordner>

Das Skript liest die Stadtskizzen `Dunmar/Dunmar-Skizze-von-oben.svg`, `Rabenwacht/Rabenwacht-Skizze-von-oben.svg` und `Vellamar/Vellamar-Skizze-von-oben.svg` und setzt sie massstäblich ein. Ändert sich eine Stadtskizze, genügt ein neuer Lauf. Das PNG entsteht als Screenshot der SVG (2700 × 2000).

Im Skript oben stehen:

- `M`: Meter pro Karteneinheit (12, die Karte ist 24 km breit). Vorschlag.
- `NAME_STADT`, `NAME_SEE`, `NAME_UMFAHRUNG`, `NAME_WASSERWEG`: Vellamar (am 20.12.2026 entschieden, vorher «Hundertsteg»), Ondrasee, Ochsengraben, Kornader (Vorschläge aus dem Vellamar-Entwurf).
- `EMB`: Lage der drei Stadtskizzen auf der Karte.
- Anschlusspunkte, an denen Fluss und Strassen den Rand der Stadtskizzen schneiden: `RIV_R`, `R_S`, `R_NE`, `R_W` (Rabenwacht, aus `Rabenwacht/Lage-und-Fluss.md`) und `H_RIVIN`, `H_GRAUOUT`, `H_KORNADER`, `H_MAINROAD`, `H_WEST` (Vellamar, aus `Vellamar/skizze-erzeugen.py`). Ändern sie sich dort, hier nachziehen, damit alles ohne Sprung anschliesst.

## Was Vorschlag ist

Massstab und Wege (Dunmar bis Rabenwacht 15 km), die Kornader als ausgebaute Ysra mit Hafenbecken vor Dunmar, Lage der Dörfer, Wälder und Felder. See, Flussarme und Ochsengraben stammen aus der Vellamar-Skizze.
