"""Moteur de dessin « plume large » : on balaie une plume (ellipse) le long d'une ligne centrale.

Une plume plate large de w et haute de t donne naturellement le contraste d'une écriture :
verticales épaisses (w), horizontales fines (t), diagonales entre les deux. C'est le principe
des polices « à contraste » (Garamond, Didot, Cormorant...) mais ici calculé par du code.

Toutes les formes produites sont des polygones fermés orientés dans le sens horaire (règle TrueType).
Elles se chevauchent ; la fusion est faite ensuite par skia-pathops (voir construire.py).
"""
import math


def pol(cx, cy, rx, ry, deg):
    return (cx + rx * math.cos(math.radians(deg)), cy + ry * math.sin(math.radians(deg)))


def arc(cx, cy, rx, ry, a0, a1, pas=6):
    """Points d'un arc d'ellipse, de a0 à a1 (degrés, dans un sens ou l'autre)."""
    n = max(2, int(abs(a1 - a0) / pas) + 1)
    return [pol(cx, cy, rx, ry, a0 + (a1 - a0) * k / (n - 1)) for k in range(n)]


def aire(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2


def horaire(p):
    return p if aire(p) < 0 else p[::-1]


def enveloppe(points):
    """Enveloppe convexe (chaîne monotone). Le balayage d'une plume convexe sur un segment est convexe."""
    pts = sorted(set((round(x, 3), round(y, 3)) for x, y in points))
    if len(pts) < 3:
        return pts

    def croix(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    bas, haut = [], []
    for p in pts:
        while len(bas) >= 2 and croix(bas[-2], bas[-1], p) <= 0:
            bas.pop()
        bas.append(p)
    for p in reversed(pts):
        while len(haut) >= 2 and croix(haut[-2], haut[-1], p) <= 0:
            haut.pop()
        haut.append(p)
    return bas[:-1] + haut[:-1]


def coupe_y(poly, ymin, ymax):
    """Découpe un polygone convexe entre deux horizontales (Sutherland-Hodgman)."""
    def coupe(pts, garde, inter):
        sortie = []
        for i, p in enumerate(pts):
            q = pts[(i + 1) % len(pts)]
            if garde(p):
                sortie.append(p)
            if garde(p) != garde(q):
                sortie.append(inter(p, q))
        return sortie
    if ymin is not None:
        poly = coupe(poly, lambda p: p[1] >= ymin,
                     lambda p, q: (p[0] + (q[0] - p[0]) * (ymin - p[1]) / (q[1] - p[1]), ymin))
    if ymax is not None and poly:
        poly = coupe(poly, lambda p: p[1] <= ymax,
                     lambda p, q: (p[0] + (q[0] - p[0]) * (ymax - p[1]) / (q[1] - p[1]), ymax))
    return poly


class Dessin:
    """Un glyphe en cours de dessin : une pile de polygones qui se chevauchent."""

    def __init__(self, P):
        self.P = P
        self.polys = []
        self.ox = 0   # décalage horizontal appliqué à tout ce qu'on dessine (pour coller deux dessins : œ)

    def _ajoute(self, pts):
        if len(pts) >= 3:
            self.polys.append(horaire([(x + self.ox, y) for x, y in pts]))

    def rect(self, x0, y0, x1, y1):
        self._ajoute([(x0, y0), (x0, y1), (x1, y1), (x1, y0)])

    def poly(self, pts):
        self._ajoute(pts)

    def trait(self, pts, a=None, b=None, n=16):
        """Balaie la plume (demi-axes a, b ; par défaut w/2 et t/2) le long de la polyligne pts."""
        a = self.P["w"] / 2 if a is None else a
        b = self.P["t"] / 2 if b is None else b
        plume = [(a * math.cos(2 * math.pi * k / n), b * math.sin(2 * math.pi * k / n)) for k in range(n)]
        if len(pts) == 1:
            self._ajoute([(pts[0][0] + x, pts[0][1] + y) for x, y in plume])
            return
        for p, q in zip(pts, pts[1:]):
            if p == q:
                continue
            self._ajoute(enveloppe([(p[0] + x, p[1] + y) for x, y in plume] +
                                   [(q[0] + x, q[1] + y) for x, y in plume]))

    def ligne(self, p, q, ep, ymin=None, ymax=None, ext0=True, ext1=True):
        """Trait d'épaisseur constante ep (diagonales). Les bouts marqués ext sont prolongés puis coupés à ymin/ymax :
        on obtient ainsi des extrémités bien horizontales, posées sur la ligne de base ou à la hauteur des capitales."""
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        e = 2 * ep + 60
        if ext0:
            p = (p[0] - ux * e, p[1] - uy * e)
        if ext1:
            q = (q[0] + ux * e, q[1] + uy * e)
        nx, ny = -uy * ep / 2, ux * ep / 2
        poly = [(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny)]
        self._ajoute(coupe_y(poly, ymin, ymax))

    def anneau(self, x0, y0, x1, y1):
        """Ellipse fermée dont l'extérieur remplit exactement la boîte (x0,y0)-(x1,y1)."""
        P = self.P
        rx, ry = (x1 - x0 - P["w"]) / 2, (y1 - y0 - P["t"]) / 2
        self.trait(arc((x0 + x1) / 2, (y0 + y1) / 2, rx, ry, 0, 360))

    def tourne180(self, largeur, hauteur):
        self.polys = [horaire([(largeur - x, hauteur - y) for x, y in p]) for p in self.polys]
