"""Halterung für die LG Magic Remote, zum Ankleben seitlich am TV-Rahmen.

Aufruf:  pip install build123d && python halterung.py
Erzeugt STL (rechts/links/Passprobe) und STEP im Ordner dieses Skripts.

Koordinaten der rechten Version: x = weg vom TV, y = nach hinten zur Wand,
z = nach oben. Die Klebefläche liegt bei x = 0, die Vorderkante bei y = 0.
"""
from pathlib import Path
from build123d import *

# ---- Fernbedienung (mm) - bei Bedarf nachmessen und hier anpassen ----------
FB_BREITE = 42.0      # Breite im unteren Drittel
FB_DICKE = 31.0       # Dicke am Batteriefach
SPIEL_BREITE = 2.5    # Gesamtspiel
SPIEL_DICKE = 2.0
TASTEN_AB = 44.0      # Höhe der untersten Taste über dem unteren Ende

# ---- Klebesteg am TV-Rahmen ------------------------------------------------
STEG_BREITE = 14.0    # höchstens so breit wie der plane Metallrahmen
STEG_START = 1.0      # Abstand zur Vorderkante
STEG_DICKE = 1.2      # hält den Köcher auf Abstand zur TV-Rückseite

# ---- Köcher ----------------------------------------------------------------
WAND = 2.4
RUECKWAND = 2.8
BODEN = 2.4
LIPPE = TASTEN_AB - 6.0   # Vorderwand endet 6 mm unter den Tasten
SEITE_H = 74.0            # Höhe, in der die Seitenwände in die Rückwand laufen
HOEHE = 114.0             # Gesamthöhe = verfügbare Klebelänge
R_INNEN = 3.0
R_WIEGE = 13.0            # Rundung am Köcherboden (Fernbedienung ca. 15)

X_RUECK = STEG_DICKE
X_INNEN = X_RUECK + RUECKWAND
X_LIPPE = X_INNEN + FB_DICKE + SPIEL_DICKE
X_AUSSEN = X_LIPPE + WAND
INNEN_B = FB_BREITE + SPIEL_BREITE
TIEFE = INNEN_B + 2 * WAND
STREIFEN_B = STEG_START + STEG_BREITE + 2.0   # Breite der Rückwand ganz oben


def grundriss(x0, x1, y0, y1, radien):
    """Rechteck mit Radien in der Reihenfolge (x0y0, x1y0, x1y1, x0y1)."""
    a, b, c, d = radien
    k = 0.7071067811865476
    with BuildSketch(Plane.XY) as s:
        with BuildLine():
            Line((x0 + a, y0), (x1 - b, y0))
            ThreePointArc((x1 - b, y0), (x1 - b + b * k, y0 + b - b * k), (x1, y0 + b))
            Line((x1, y0 + b), (x1, y1 - c))
            ThreePointArc((x1, y1 - c), (x1 - c + c * k, y1 - c + c * k), (x1 - c, y1))
            Line((x1 - c, y1), (x0 + d, y1))
            ThreePointArc((x0 + d, y1), (x0 + d - d * k, y1 - d + d * k), (x0, y1 - d))
            Line((x0, y1 - d), (x0, y0 + a))
            ThreePointArc((x0, y0 + a), (x0 + a - a * k, y0 + a - a * k), (x0 + a, y0))
        make_face()
    return s.sketch


def hohlraum():
    """Raum für die Fernbedienung, zur Rückwand hin offen (x < X_INNEN)."""
    r = R_INNEN
    kontur = extrude(grundriss(X_RUECK - 5, X_LIPPE, WAND, WAND + INNEN_B, (0.1, r, r, 0.1)), HOEHE * 2)
    y0, y1, z0, r = WAND, WAND + INNEN_B, BODEN, R_WIEGE
    k = r * (1 - 0.7071067811865476)
    with BuildSketch(Plane.YZ) as s:
        with BuildLine():
            Line((y0 + r, z0), (y1 - r, z0))
            ThreePointArc((y1 - r, z0), (y1 - k, z0 + k), (y1, z0 + r))
            Polyline((y1, z0 + r), (y1, HOEHE * 2), (y0, HOEHE * 2), (y0, z0 + r))
            ThreePointArc((y0, z0 + r), (y0 + k, z0 + k), (y0 + r, z0))
        make_face()
    return kontur & extrude(s.sketch, 60, both=True)


def seitenprofil():
    """Silhouette von vorn: niedrige Lippe, geschwungen zur Rückwand hoch."""
    zl = BODEN + LIPPE
    x0 = X_INNEN - 0.2   # überlappt mit der Rückwand
    with BuildSketch(Plane.XZ) as s:
        with BuildLine():
            Polyline((x0, SEITE_H), (x0, 0), (X_AUSSEN + 5, 0), (X_AUSSEN + 5, zl), (X_LIPPE - 1, zl))
            Spline((X_LIPPE - 1, zl), (x0, SEITE_H), tangents=[(-1, 0), (-0.3, 0.95)],
                   tangent_scalars=[1.1, 1.1])
        make_face()
    return extrude(s.sketch, -TIEFE)


def rueckwandprofil():
    """Von der Seite: oben schmaler Streifen vorn, unten volle Köchertiefe."""
    r = 5.0
    k = r * (1 - 0.7071067811865476)
    b = STREIFEN_B
    with BuildSketch(Plane.YZ) as s:
        with BuildLine():
            Polyline((0, HOEHE - r), (0, 0), (TIEFE, 0), (TIEFE, SEITE_H + 3))
            Spline((TIEFE, SEITE_H + 3), (b, HOEHE - 14), tangents=[(0, 1), (0, 1)],
                   tangent_scalars=[1.0, 1.0])
            Line((b, HOEHE - 14), (b, HOEHE - r))
            ThreePointArc((b, HOEHE - r), (b - k, HOEHE - k), (b - r, HOEHE))
            Line((b - r, HOEHE), (r, HOEHE))
            ThreePointArc((r, HOEHE), (k, HOEHE - k), (0, HOEHE - r))
        make_face()
    return extrude(s.sketch, X_INNEN)


def aussenform(hoehe):
    r = R_INNEN + WAND + 1.0
    return extrude(grundriss(X_RUECK, X_AUSSEN, 0, TIEFE, (0.8, r, r, 2.5)), hoehe)


def halterung():
    # 1. Becher: Boden, Seitenwände und Lippe mit verrundetem Rand
    becher = (aussenform(HOEHE) & seitenprofil()) - hohlraum()
    zl = BODEN + LIPPE
    x0 = X_INNEN - 0.2
    rand = [e for e in becher.edges()
            if e.bounding_box().min.Z > zl - 0.1 and e.bounding_box().max.X > x0 + 0.1]
    becher = fillet(rand, 0.9)

    # 2. Rückwand, oben zum Klebestreifen verjüngt, mit erhabenem Klebesteg
    steg = Pos(0, STEG_START, 0) * extrude(
        Polygon((0, 0), (STEG_DICKE + 1, 0), (STEG_DICKE + 1, STEG_BREITE + STEG_DICKE),
                (STEG_DICKE, STEG_BREITE + STEG_DICKE), (0, STEG_BREITE), align=None), HOEHE)
    rueckwand = (aussenform(HOEHE) + steg) & rueckwandprofil()
    teil = becher + rueckwand

    # 3. Langloch im Boden: Staub fällt durch
    teil -= Pos((X_INNEN + X_LIPPE) / 2, TIEFE / 2, -1) * extrude(SlotOverall(22, 9, rotation=90), BODEN + 2)

    # 4. Fase am Druckbett gegen Elefantenfuß, die Klebeseite bleibt unberührt
    unten = [e for e in teil.edges() if e.bounding_box().max.Z < 0.01
             and e.bounding_box().max.X > X_LIPPE - 6
             and (e.bounding_box().min.Y < 0.01 or e.bounding_box().max.Y > TIEFE - 0.01)]
    return Part(chamfer(unten, 0.5).wrapped)


def passprobe():
    """8 mm hoher Ring mit dem Innenmaß des Köchers."""
    ring = aussenform(8) - Pos(0, 0, -50) * hohlraum()
    return Part((ring + (aussenform(8) & Box(2 * X_INNEN, 4 * TIEFE, 40))).wrapped)


if __name__ == "__main__":
    ziel = Path(__file__).resolve().parent
    rechts = halterung()
    links = Part(mirror(rechts, about=Plane.YZ).wrapped)
    for name, teil in {"halterung_rechts": rechts, "halterung_links": links,
                       "passprobe": passprobe()}.items():
        export_stl(teil, str(ziel / f"{name}.stl"), tolerance=0.02, angular_tolerance=0.1)
        if name != "passprobe":
            export_step(teil, str(ziel / f"{name}.step"))
        g = teil.bounding_box().size
        print(f"{name}: {g.X:.1f} x {g.Y:.1f} x {g.Z:.1f} mm, {teil.volume/1000:.1f} cm3, "
              f"gueltig={teil.is_valid}, Koerper={len(teil.solids())}")
