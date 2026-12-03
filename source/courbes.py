"""Contours polygonaux → vraies courbes de Bézier.

Le moteur produit des polygones (balayage d'une plume, fusionnés par skia-pathops). Vus en grand,
ils montrent leurs facettes et de petites ondulations là où deux morceaux de balayage se raccordent.
On reconstruit donc chaque contour avec de vraies courbes :

1. on repère les COINS (empattements, pointes, jonctions nettes) en mesurant le virage du contour
   sur une petite distance de part et d'autre de chaque sommet, et non d'un sommet à l'autre :
   une facette de quelques unités n'est pas un coin ;
2. entre deux coins, un morceau presque droit reste une droite ; sinon on le rééchantillonne,
   on gomme les ondulations par un lissage de Taubin (qui ne fait pas maigrir les formes),
   puis on ajuste des cubiques par l'algorithme de Schneider (Graphics Gems, 1990) ;
3. les cubiques sont converties en quadratiques TrueType par cu2qu (fontTools).

Python pur, sans dépendance de plus."""
import math

from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

DIST_COIN = 9.0       # distance (unités) sur laquelle on mesure le virage autour d'un sommet
ANGLE_COIN = 34.0     # virage au-delà duquel c'est un coin (degrés)
TOL_DROITE = 0.9      # écart maximal pour garder une droite
PAS = 4.0             # pas du rééchantillonnage
TOL_FIT = 0.8         # erreur maximale de l'ajustement cubique (unités)
TOL_QUAD = 0.5        # erreur maximale cubique → quadratique
LONG = 40.0           # un bord droit au moins aussi long reste une droite


# ── petite géométrie ────────────────────────────────────────────────────────────
def _sub(a, b): return (a[0] - b[0], a[1] - b[1])
def _add(a, b): return (a[0] + b[0], a[1] + b[1])
def _mul(a, k): return (a[0] * k, a[1] * k)
def _dot(a, b): return a[0] * b[0] + a[1] * b[1]
def _len(a): return math.hypot(a[0], a[1])


def _norm(a):
    L = _len(a)
    return (a[0] / L, a[1] / L) if L > 1e-9 else (0.0, 0.0)


def _point_a(P, cum, s):
    """Point du polygone fermé P à l'abscisse curviligne s (modulo le périmètre)."""
    tot = cum[-1]
    s %= tot
    lo, hi = 0, len(cum) - 1
    while lo < hi - 1:
        m = (lo + hi) // 2
        if cum[m] <= s: lo = m
        else: hi = m
    a, b = P[lo % len(P)], P[(lo + 1) % len(P)]
    seg = cum[lo + 1] - cum[lo]
    t = (s - cum[lo]) / seg if seg else 0
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _coins(P):
    n = len(P)
    cum = [0.0]
    for i in range(n):
        cum.append(cum[-1] + _len(_sub(P[(i + 1) % n], P[i])))
    vir = []
    for i in range(n):
        av = _point_a(P, cum, cum[i] - DIST_COIN)
        ap = _point_a(P, cum, cum[i] + DIST_COIN)
        v1, v2 = _norm(_sub(P[i], av)), _norm(_sub(ap, P[i]))
        c = max(-1.0, min(1.0, _dot(v1, v2)))
        vir.append(math.degrees(math.acos(c)))
    # coin = virage fort ET maximum local dans son voisinage (un coin n'est compté qu'une fois)
    coins = []
    for i in range(n):
        if vir[i] < ANGLE_COIN:
            continue
        voisin_plus_fort = False
        for j in range(n):
            if j == i:
                continue
            d = abs(cum[j] - cum[i]); d = min(d, cum[-1] - d)
            if d < DIST_COIN and (vir[j] > vir[i] or (vir[j] == vir[i] and j < i)):
                voisin_plus_fort = True; break
        if not voisin_plus_fort:
            coins.append(i)
    return coins


def _reechantillonner(Q):
    L = sum(_len(_sub(Q[i + 1], Q[i])) for i in range(len(Q) - 1))
    m = max(2, int(round(L / PAS)))
    cum = [0.0]
    for i in range(len(Q) - 1):
        cum.append(cum[-1] + _len(_sub(Q[i + 1], Q[i])))
    sortie, j = [], 0
    for k in range(m + 1):
        s = L * k / m
        while j < len(Q) - 2 and cum[j + 1] < s:
            j += 1
        seg = cum[j + 1] - cum[j]
        t = (s - cum[j]) / seg if seg else 0
        sortie.append((Q[j][0] + (Q[j + 1][0] - Q[j][0]) * t, Q[j][1] + (Q[j + 1][1] - Q[j][1]) * t))
    return sortie


def _taubin(Q, ferme, iterations=90, lam=0.5, mu=-0.53):
    Q = list(Q)
    n = len(Q)
    if n < 5:
        return Q
    for _ in range(iterations):
        for f in (lam, mu):
            R = list(Q)
            for i in range(n):
                if not ferme and (i == 0 or i == n - 1):
                    continue
                a, b = Q[i - 1], Q[(i + 1) % n]
                R[i] = (Q[i][0] + f * ((a[0] + b[0]) / 2 - Q[i][0]), Q[i][1] + f * ((a[1] + b[1]) / 2 - Q[i][1]))
            Q = R
    return Q


# ── Schneider ───────────────────────────────────────────────────────────────────
def _bez(b, t):
    u = 1 - t
    return (u**3 * b[0][0] + 3 * u * u * t * b[1][0] + 3 * u * t * t * b[2][0] + t**3 * b[3][0],
            u**3 * b[0][1] + 3 * u * u * t * b[1][1] + 3 * u * t * t * b[2][1] + t**3 * b[3][1])


def _bez1(b, t):
    u = 1 - t
    return (3 * u * u * (b[1][0] - b[0][0]) + 6 * u * t * (b[2][0] - b[1][0]) + 3 * t * t * (b[3][0] - b[2][0]),
            3 * u * u * (b[1][1] - b[0][1]) + 6 * u * t * (b[2][1] - b[1][1]) + 3 * t * t * (b[3][1] - b[2][1]))


def _bez2(b, t):
    u = 1 - t
    return (6 * u * (b[2][0] - 2 * b[1][0] + b[0][0]) + 6 * t * (b[3][0] - 2 * b[2][0] + b[1][0]),
            6 * u * (b[2][1] - 2 * b[1][1] + b[0][1]) + 6 * t * (b[3][1] - 2 * b[2][1] + b[1][1]))


def _param(Q):
    u = [0.0]
    for i in range(1, len(Q)):
        u.append(u[-1] + _len(_sub(Q[i], Q[i - 1])))
    return [x / u[-1] for x in u] if u[-1] else u


def _generer(Q, u, t1, t2):
    p0, p3 = Q[0], Q[-1]
    C = [[0.0, 0.0], [0.0, 0.0]]; X = [0.0, 0.0]
    for i, t in enumerate(u):
        a1 = _mul(t1, 3 * (1 - t) ** 2 * t)
        a2 = _mul(t2, 3 * (1 - t) * t * t)
        C[0][0] += _dot(a1, a1); C[0][1] += _dot(a1, a2); C[1][1] += _dot(a2, a2)
        base = _bez((p0, p0, p3, p3), t)
        tmp = _sub(Q[i], base)
        X[0] += _dot(a1, tmp); X[1] += _dot(a2, tmp)
    C[1][0] = C[0][1]
    det = C[0][0] * C[1][1] - C[1][0] * C[0][1]
    if abs(det) > 1e-12:
        al = (X[0] * C[1][1] - X[1] * C[0][1]) / det
        ar = (C[0][0] * X[1] - C[1][0] * X[0]) / det
    else:
        al = ar = 0
    seg = _len(_sub(p3, p0))
    eps = 1e-6 * seg
    if al < eps or ar < eps:
        al = ar = seg / 3
    return (p0, _add(p0, _mul(t1, al)), _add(p3, _mul(t2, ar)), p3)


def _erreur(Q, b, u):
    pire, idx = 0.0, len(Q) // 2
    for i in range(1, len(Q) - 1):
        d = _len(_sub(_bez(b, u[i]), Q[i]))
        if d > pire:
            pire, idx = d, i
    return pire, idx


def _reparam(Q, b, u):
    v = []
    for p, t in zip(Q, u):
        d = _sub(_bez(b, t), p); d1 = _bez1(b, t); d2 = _bez2(b, t)
        den = _dot(d1, d1) + _dot(d, d2)
        v.append(min(1.0, max(0.0, t - _dot(d, d1) / den)) if abs(den) > 1e-12 else t)
    return v


def _ajuster(Q, t1, t2, tol):
    if len(Q) == 2:
        d = _len(_sub(Q[1], Q[0])) / 3
        return [(Q[0], _add(Q[0], _mul(t1, d)), _add(Q[1], _mul(t2, d)), Q[1])]
    u = _param(Q)
    b = _generer(Q, u, t1, t2)
    err, idx = _erreur(Q, b, u)
    if err < tol:
        return [b]
    if err < tol * 4:
        for _ in range(20):
            u = _reparam(Q, b, u)
            b = _generer(Q, u, t1, t2)
            err, idx = _erreur(Q, b, u)
            if err < tol:
                return [b]
    idx = max(1, min(len(Q) - 2, idx))
    tc = _norm(_sub(Q[idx - 1], Q[idx + 1]))
    return _ajuster(Q[:idx + 1], t1, tc, tol) + _ajuster(Q[idx:], _mul(tc, -1), t2, tol)


def _tangente_debut(Q):
    k = min(len(Q) - 1, 3)
    return _norm(_sub(Q[k], Q[0]))


def _tangente_fin(Q):
    k = min(len(Q) - 1, 3)
    return _norm(_sub(Q[-1 - k], Q[-1]))


def _droit(Q):
    a, b = Q[0], Q[-1]
    d = _sub(b, a); L = _len(d)
    if L < 1e-9:                                   # boucle qui revient à son point de départ : jamais droite
        return max(_len(_sub(p, a)) for p in Q) < TOL_DROITE
    return max(abs((p[0] - a[0]) * d[1] - (p[1] - a[1]) * d[0]) / L for p in Q) < TOL_DROITE


def contour_en_courbes(P):
    """P : polygone fermé (liste de points). Renvoie une liste de morceaux : ('l', p) ou ('c', b1, b2, p3),
    à partir du point de départ renvoyé en premier."""
    # sommets dédoublonnés
    R = []
    for p in P:
        if not R or _len(_sub(p, R[-1])) > 0.05:
            R.append(p)
    if len(R) > 1 and _len(_sub(R[0], R[-1])) <= 0.05:
        R.pop()
    P = R
    if len(P) < 3:
        return P[0], [("l", p) for p in P[1:]]
    P = _fusionner_alignes(P)
    n = len(P)
    coins = set(_coins(P))
    # bords droits longs (fûts, empattements, barres) : ils restent des droites, et les courbes voisines
    # partent dans leur prolongement (tangente imposée) : pas de bosse au raccord fût / congé
    longs = {i for i in range(n) if _len(_sub(P[(i + 1) % n], P[i])) >= LONG}
    ruptures = sorted(coins | longs | {(i + 1) % n for i in longs})
    if not ruptures:                                   # courbe fermée sans coin : on la lisse en entier
        Q = _taubin(_reechantillonner(P + [P[0]])[:-1], ferme=True)
        i0 = min(range(len(Q)), key=lambda i: (Q[i][0], Q[i][1]))
        Q = Q[i0:] + Q[:i0 + 1]
        t = _norm(_sub(Q[1], Q[-2]))
        morceaux = [("c", b[1], b[2], b[3]) for b in _ajuster(Q, t, _mul(t, -1), TOL_FIT)]
        return Q[0], morceaux
    depart = P[ruptures[0]]
    morceaux = []
    for k, c in enumerate(ruptures):
        fin = ruptures[(k + 1) % len(ruptures)]
        Q = [P[i % n] for i in range(c, (fin if fin > c else fin + n) + 1)]
        if len(Q) == 2 or _droit(Q):
            morceaux.append(("l", Q[-1]))
            continue
        Q2 = _taubin(_reechantillonner(Q), ferme=False)
        Q2[0], Q2[-1] = Q[0], Q[-1]
        t1, t2 = _tangente_debut(Q2), _tangente_fin(Q2)
        if c not in coins and (c - 1) % n in longs:        # on sort d'un bord droit : même direction
            t1 = _norm(_sub(P[c], P[(c - 1) % n]))
        if fin not in coins and fin in longs:              # on entre dans un bord droit
            t2 = _norm(_sub(P[fin], P[(fin + 1) % n]))
        for b in _ajuster(Q2, t1, t2, TOL_FIT):
            morceaux.append(("c", b[1], b[2], b[3]))
    return depart, morceaux


def _fusionner_alignes(P, tol_deg=0.4):
    """Retire les sommets alignés avec leurs voisins (skia coupe parfois un bord droit en plusieurs morceaux)."""
    change = True
    while change and len(P) > 3:
        change = False
        for i in range(len(P)):
            a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]
            v1, v2 = _norm(_sub(b, a)), _norm(_sub(c, b))
            if math.degrees(math.acos(max(-1.0, min(1.0, _dot(v1, v2))))) < tol_deg and _len(_sub(b, a)) > 6 and _len(_sub(c, b)) > 6:
                del P[i]; change = True
                break
    return P


def courbes(font):
    """Remplace les contours polygonaux de chaque glyphe simple par des courbes quadratiques."""
    glyf = font["glyf"]
    for nom in font.getGlyphOrder():
        g = glyf[nom]
        if g.isComposite() or g.numberOfContours <= 0:
            continue
        coords = list(g.coordinates); fins = list(g.endPtsOfContours); flags = list(g.flags)
        tt = TTGlyphPen(None)
        pen = Cu2QuPen(tt, TOL_QUAD, reverse_direction=False)
        debut = 0
        for fin in fins:
            P = [tuple(map(float, c)) for c in coords[debut:fin + 1]]
            assert all(f & 1 for f in flags[debut:fin + 1]), f"{nom} : contour déjà courbe"
            debut = fin + 1
            p0, morceaux = contour_en_courbes(P)
            pen.moveTo(p0)
            for m in morceaux:
                if m[0] == "l":
                    if _len(_sub(m[1], p0)) > 1e-6 or m is not morceaux[-1]:
                        pen.lineTo(m[1])
                else:
                    pen.curveTo(m[1], m[2], m[3])
            pen.closePath()
        neuf = tt.glyph()
        neuf.recalcBounds(glyf)
        glyf[nom] = neuf
