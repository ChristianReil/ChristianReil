# Halterung für die LG Magic Remote

Köcher zum Ankleben an die Seite des Fernsehers, ohne Bohren und ohne Klemme am Display.

![Vorschau](vorschau.png)

| Datei | Zweck |
|---|---|
| `passprobe.stl` | 8 mm hoher Ring, zuerst drucken |
| `halterung_links.stl` / `.step` | für die linke TV-Seite (von vorn gesehen) |
| `halterung_rechts.stl` / `.step` | für die rechte TV-Seite |
| `halterung.py` | parametrische Quelle (build123d) |

## Vorher messen

Die Maße stammen aus Händlerangaben und Fotos, nicht vom Messschieber.

| Maß | Angenommen | Grenze |
|---|---|---|
| Fernbedienung, unteres Drittel | 42 × 31 mm | passt bis 44 × 32,5 mm |
| Planer Metallrahmen seitlich am TV | 12 bis 16 mm (aus Foto geschätzt) | ab 14 mm für Powerstrips Small, sonst 12-mm-Klebeband |
| Freiraum hinter dem Metallrahmen bis zur Wand | nicht bekannt | mindestens 45 mm |

Bei Abweichungen die Werte oben in `halterung.py` ändern und das Skript neu starten.

## Drucken

- PETG, 0,2 mm Schichthöhe, 3 bis 4 Außenlinien
- Aufrecht drucken, so wie die Datei ausgerichtet ist, ohne Stützstruktur
- Z-Naht nicht auf den Klebesteg legen

## Ankleben

1. Rahmen und Klebesteg mit Isopropanol reinigen.
2. Zwei tesa Powerstrips Small auf den Steg kleben, einen oben und einen unten. Die Zuglaschen
   stehen oben bzw. unten über, damit sich die Halterung wieder lösen lässt.
3. Vorderkante bündig zum Metallrahmen ansetzen und andrücken. Nicht auf das Displayglas kleben
   oder drücken und keine Lüftungsschlitze abdecken.
