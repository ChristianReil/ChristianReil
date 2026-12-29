"""Vorauslegung Luftkühlstrecke: PLA 1,75 mm, 150 °C nach dem Wasserbecken auf 50 °C.

1. Lüfter gegen Schlitze: Welche Strahlgeschwindigkeit stellt sich ein?
2. Strang: Wie viele Meter Luft braucht es bei 40 und 50 m/min?
Abschätzung, keine Messung. Nur numpy.
"""
import numpy as np

RHO_L, CD = 1.18, 0.62        # Luft 25 °C; Ausflusszahl scharfkantiger Schlitz
A_LUEFTER = 0.0105            # freie Fläche 120er Lüfter, m²
ZETA = 1.0                    # Gitter, Ansaugung, Umlenkung im Kasten
ANTEIL = 0.6                  # Luftgeschwindigkeit am Strang / Strahlgeschwindigkeit (Annahme, 0,4 bis 1,0)
D = 1.75e-3
PLA = dict(rho=1240, cp=1900, lam=0.17)

LUEFTER = {                   # Qmax m³/h, pmax Pa, W; Kennlinie als Gerade angenähert
    '120x25 Standard': (184, 62, 5),       # Sunon EEC0252B1; Druck von baugleicher Klasse, ungeprüft
    '120x38 stark':    (323, 162, 18.2),   # Sunon PMD2412PMB1-A
}

def betriebspunkt(n_pro_m, l, b=5, teilung=10, q=184, p=62):
    a = 2 * l * b / teilung * 1e-3
    q0 = n_pro_m * q / 3600
    k = RHO_L / 2 * (1 / (CD * a) ** 2 + ZETA / (n_pro_m * A_LUEFTER) ** 2)
    Q = (-p / q0 + np.sqrt((p / q0) ** 2 + 4 * k * p)) / (2 * k)
    return dict(v=Q / (CD * a), q=Q * 3600, last=Q / q0, dp=p * (1 - Q / q0))

def alpha(v, tm=62):
    nu, lam, pr = 1.9e-5, 0.0285, 0.70
    return 0.683 * (v * D / nu) ** 0.466 * pr ** (1 / 3) * lam / D

def strang(a, t_um, v_abzug, t0, laenge, n=24, T=None):
    """Radiale Wärmeleitung, implizit. a, t_um konstant. Rückgabe x, Kern, Mittel, Profil."""
    r = D / 2; dr = r / n
    vol = (np.arange(n) + .5) * dr * dr
    lam, dt = PLA['lam'], 0.01
    g = lam * np.arange(1, n) * dr / dr
    gw = 1 / (1 / (a * r) + dr / 2 / (lam * r))
    m = PLA['rho'] * PLA['cp'] * vol / dt
    A = np.diag(m) + np.diag(np.r_[g, 0] + np.r_[0, g]) - np.diag(g, 1) - np.diag(g, -1)
    A[-1, -1] += gw
    inv = np.linalg.inv(A)
    T = np.full(n, float(t0)) if T is None else T.copy()
    x, kern, mit = [0.], [T[0]], [(T * vol).sum() / vol.sum()]
    for i in range(int(round(laenge / (v_abzug / 60 * dt)))):
        s = m * T; s[-1] += gw * t_um
        T = inv @ s
        x.append((i + 1) * v_abzug / 60 * dt); kern.append(T[0]); mit.append((T * vol).sum() / vol.sum())
    return np.array(x), np.array(kern), np.array(mit), T

def laenge_bis(ziel, a, t_um, v, t0, was='kern'):
    x, k, m, _ = strang(a, t_um, v, t0, 30)
    y = k if was == 'kern' else m
    return x[np.argmax(y <= ziel)] if y[-1] <= ziel else float('nan')

if __name__ == '__main__':
    mkg = PLA['rho'] * np.pi * D * D / 4
    for v in (40, 50):
        P = mkg * v / 60 * PLA['cp'] * 100
        print(f'{v} m/min: Wärme 150->50 °C = {P:.0f} W, dafür reichen bei 5 K Lufterwärmung {P/(RHO_L*1007*5)*3600:.0f} m³/h')
    print('\nA) Lüfterzahl und Schlitzlänge je Flanke (Schlitz 5 mm, Steg 5 mm)')
    print('Typ              Lüfter/3m Schlitz  Strahl  am Strang  m³/h/3m  Last   L40    L50')
    for typ, (q, p, w) in LUEFTER.items():
        for n in (12, 16, 24, 40) if '25' in typ else (12, 24):
            for l in (15, 20, 25, 30, 40):
                b = betriebspunkt(n / 3, l, q=q, p=p); vs = ANTEIL * b['v']
                L = [laenge_bis(50, alpha(vs), 25, v, 150) for v in (40, 50)]
                print(f'{typ:17s} {n:3d}     {l:3d}   {b["v"]:5.1f}   {vs:5.1f}    {b["q"]*3:6.0f}  {b["last"]*100:4.0f} %  {L[0]:5.1f}  {L[1]:5.1f}')
    print('\nB) Schlitzbreite/Teilung bei 12 bzw. 24 Lüftern, Länge 25')
    for n in (12, 24):
        for b_, t_ in ((3, 8), (4, 8), (5, 10), (6, 10), (8, 14)):
            b = betriebspunkt(n / 3, 25, b_, t_)
            print(f'  {n} Lüfter  {b_}/{t_-b_} mm: v={b["v"]:.1f} m/s  Last {b["last"]*100:.0f} %')
    print('\nC) Empfindlichkeit, Luft am Strang -> Länge 150->50 (Kern)')
    for vs in (2, 3, 4, 5, 6, 8, 12):
        print(f'  {vs:2d} m/s alpha {alpha(vs):.0f}:', *[f'{v} m/min {laenge_bis(50, alpha(vs), 25, v, 150):.1f} m;' for v in (40, 50)])
    ref = alpha(4.5)
    print('\nD) bei 4,5 m/s am Strang (alpha %.0f)' % ref)
    for tl in (15, 20, 25, 30, 35):
        print(f'  Hallenluft {tl} °C:', *[f'{v}: {laenge_bis(50, ref, tl, v, 150):.1f} m' for v in (40, 50)])
    for z in (50, 55, 60):
        print(f'  Ziel {z} °C:', *[f'{v}: {laenge_bis(z, ref, 25, v, 150):.1f} m' for v in (40, 50)])
    for t0 in (200, 150, 120, 100, 80, 65):
        print(f'  Start {t0} °C:', *[f'{v}: {laenge_bis(50, ref, 25, v, t0):.1f} m' for v in (40, 50)])
    for v in (40, 50):
        x, k, m, _ = strang(ref, 25, v, 150, 15)
        print(f'  Verlauf {v} m/min Kern:', *[f'{l} m {np.interp(l, x, k):.0f}/{np.interp(l, x, m):.0f};' for l in (1, 3, 6, 9, 12)])
    print('\nE) Wasser: Kern/Mittel nach x m')
    for aw in (800, 1500):
        for tw in (20, 40):
            for v in (40, 50):
                x, k, m, _ = strang(aw, tw, v, 200, 6)
                print(f'  a={aw} Wasser {tw} °C {v} m/min ab 200:', *[f'{l} m {np.interp(l, x, k):.0f}/{np.interp(l, x, m):.0f};' for l in (.5, 1, 1.5, 2, 3, 4)],
                      f'Mittel 150 nach {x[np.argmax(m<=150)]:.2f} m')
    print('\nG) Empfehlung: 12 Lüfter 120x25 je 3 m, Schlitz 5x20, Steg 5')
    vs = ANTEIL * betriebspunkt(4, 20)['v']
    for name, a_ in (('Empfehlung', alpha(vs)), ('24 starke', alpha(ANTEIL * betriebspunkt(8, 20, q=323, p=162)['v'])),
                     ('12 starke', alpha(ANTEIL * betriebspunkt(4, 20, q=323, p=162)['v']))):
        for v in (40, 50):
            x, k, m, _ = strang(a_, 25, v, 150, 15)
            print(f'  {name} {v} m/min, alpha {a_:.0f}: Kern/Mittel', *[f'{l} m {np.interp(l, x, k):.0f}/{np.interp(l, x, m):.0f};' for l in (1, 3, 6, 9, 12)],
                  f'50 °C nach {x[np.argmax(k<=50)]:.1f} m, 60 °C nach {x[np.argmax(k<=60)]:.1f} m')
    print('  Band (Luft am Strang 40 bis 100 % des Strahls; Lambda 0,13; cp 1800/2000):')
    for v in (40, 50):
        r_ = []
        for an in (0.4, 1.0):
            for la in (0.13, 0.19):
                for cp in (1800, 2000):
                    PLA.update(lam=la, cp=cp); r_.append(laenge_bis(50, alpha(an / ANTEIL * vs), 25, v, 150))
        PLA.update(lam=0.17, cp=1900)
        print(f'    {v} m/min: {min(r_):.1f} bis {max(r_):.1f} m')
    print('\nH) Mehr Wasser statt mehr Luft: ab Mittel 150 °C, Wasser alpha 1000')
    for tw in (20, 40):
        for v in (40, 50):
            aus = []
            for w in (0, 0.5, 1, 1.5, 2, 3):
                x, k, m, T = strang(1000, tw, v, 200, 3)
                x0 = x[np.argmax(m <= 150)]
                T = strang(1000, tw, v, 200, x0 + w)[3]
                x, k, m, _ = strang(alpha(vs), 25, v, 0, 30, T=T)
                aus.append(f'+{w} m: Mittel {m[0]:.0f}, Luft {x[len(k)-1-np.argmax(k[::-1]>50)]:.1f} m')
            print(f'  Wasser {tw} °C, {v} m/min:', ' | '.join(aus))
    print('\nF) Zahlenkontrolle: Blockkapazität von Hand', end=' ')
    tau = PLA['rho'] * PLA['cp'] * D / 4 / ref
    print(f'tau {tau:.1f} s -> {tau*40/60*np.log(125/25):.1f} m bei 40 m/min (Mittelwert, ohne Kernverzug); Biot {ref*D/2/PLA["lam"]:.2f}')
