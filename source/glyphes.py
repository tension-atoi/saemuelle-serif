"""Recettes des glyphes, direction Garamond. Une même recette sert aux deux polices (Titre et Texte) :
seuls les paramètres changent (voir fontes.py).

Repère : base = 0, capitales = H, minuscules = XH, ascendantes = ASC, descendantes = -DS.
x part de 0 à l'extrémité gauche du dessin ; la marge latérale est ajoutée à la construction.

Ce qui fait « Garamond » ici :
  - la plume inclinée (axe oblique) : moteur.py ;
  - empattements à CONGÉ (courbe qui les relie au fût) : conge(), pied(), tete() ;
  - têtes de minuscules en BISEAU : tige() ;
  - GOUTTES au bout des courbes (c, r, f, a, y) : goutte() ;
  - BECS triangulaires sur E, F, L, T, Z : bec_bas(), bec_haut() ;
  - a à deux étages, g à deux boucles, e à petit œil haut placé ;
  - petite hauteur d'x, ascendantes plus hautes que les capitales.
"""
import math
from moteur import Dessin, arc, pol, coupe_y, horaire


def fabriquer(P):
    H, XH, ASC, DS = P["H"], P["XH"], P["ASC"], P["DS"]
    w, t, ts, se = P["w"], P["t"], P["ts"], P["se"]
    cu, dw, dt, ov, tb, bk = P["cu"], P["dw"], P["dt"], P["ov"], P["tb"], P["bk"]
    sl = w / 2 + se                     # demi-longueur d'un empattement, depuis le centre du fût
    D0 = Dessin(P)
    ex, ey = D0.ex, D0.ey               # demi-étendues de la plume inclinée
    G = {}

    def def_(nom, facteur_marge=1.0):
        def deco(f):
            def faire():
                D = Dessin(P)
                W = f(D)
                return D.polys, W, facteur_marge, getattr(D, "chasse", None)
            G[nom] = faire
            return f
        return deco

    # ---- briques --------------------------------------------------------------------------------------------
    BL, BH = se * 0.85, se * 0.80      # taille des congés

    def conge(D, cx, cy, dx, dy, L=None, Hb=None, n=8):
        """Congé : remplit l'angle (cx, cy) entre un fût et un empattement par une courbe concave."""
        L = BL if L is None else L
        Hb = BH if Hb is None else Hb
        pts = [(cx, cy)]
        for k in range(n + 1):
            f = math.radians(90 * k / n)
            pts.append((cx + dx * L * (1 - math.sin(f)), cy + dy * Hb * (1 - math.cos(f))))
        D.poly(pts)

    def pied(D, xs, l=None, r=None, ep=None, conges=True):
        ep = w if ep is None else ep
        l = sl if l is None else l
        r = sl if r is None else r
        D.rect(xs - l, 0, xs + r, ts)
        if not conges:                                   # sous une diagonale, pas de congé : il flotterait
            return
        if l > ep / 2 + 4:
            conge(D, xs - ep / 2, ts, -1, 1, min(BL, l - ep / 2))
        if r > ep / 2 + 4:
            conge(D, xs + ep / 2, ts, 1, 1, min(BL, r - ep / 2))

    def tete(D, xs, y, l=None, r=None, ep=None, conges=True):
        ep = w if ep is None else ep
        l = sl if l is None else l
        r = sl if r is None else r
        D.rect(xs - l, y - ts, xs + r, y)
        if not conges:
            return
        if l > ep / 2 + 4:
            conge(D, xs - ep / 2, y - ts, -1, -1, min(BL, l - ep / 2))
        if r > ep / 2 + 4:
            conge(D, xs + ep / 2, y - ts, 1, -1, min(BL, r - ep / 2))

    def montant(D, xs, y0, y1, ep=None):
        ep = w if ep is None else ep
        D.rect(xs - ep / 2, y0, xs + ep / 2, y1)

    def branche(D, pied_xy, ep, a0, a1, ymin, u=0.5):
        """Jambe de K/k : part du pied (sur la ligne de base) et s'arrête SUR l'axe du bras a0→a1 (au point u).
        Le bout est coupé le long du bras, donc entièrement noyé dans le bras : aucun ergot qui dépasse."""
        ax, ay = a1[0] - a0[0], a1[1] - a0[1]
        jx, jy = a0[0] + ax * u, a0[1] + ay * u
        dx, dy = jx - pied_xy[0], jy - pied_xy[1]; L = math.hypot(dx, dy); dx, dy = dx / L, dy / L
        nx, ny = -dy * ep / 2, dx * ep / 2

        def coupe_bras(px, py):                       # intersection de la droite (p, direction d) avec l'axe du bras
            den = dx * ay - dy * ax
            k = ((a0[0] - px) * ay - (a0[1] - py) * ax) / den
            return (px + dx * k, py + dy * k)
        q1, q2 = coupe_bras(pied_xy[0] + nx, pied_xy[1] + ny), coupe_bras(pied_xy[0] - nx, pied_xy[1] - ny)
        bas = 40                                      # on prolonge sous la ligne de base puis on coupe net à ymin
        b1 = (pied_xy[0] + nx - dx * bas, pied_xy[1] + ny - dy * bas); b2 = (pied_xy[0] - nx - dx * bas, pied_xy[1] - ny - dy * bas)
        D.poly(coupe_y([b1, q1, q2, b2], ymin, None))

    def tige(D, xs, y0, ytop, ep=None):
        """Fût de minuscule coiffé d'une tête en biseau (le haut monte vers la droite)."""
        ep = w if ep is None else ep
        L = se * 1.25
        pente = 0.32
        y_gauche = ytop - pente * (L + ep)                 # haut du biseau à sa pointe gauche
        montant(D, xs, y0, y_gauche + pente * L, ep)
        epb = ts * 2.2
        D.poly([(xs - ep / 2 - L, y_gauche), (xs + ep / 2, ytop), (xs + ep / 2, ytop - epb - pente * ep),
                (xs - ep / 2, y_gauche + pente * L - epb * 1.25)])

    def bec_bas(D, x_fin, y_haut, gauche=False):
        """Bec triangulaire qui pend au bout d'un bras (E, F, T, Z)."""
        s = -1 if gauche else 1
        D.poly([(x_fin - s * tb * 2.4, y_haut - t), (x_fin, y_haut), (x_fin - s * tb * 0.15, y_haut - bk)])

    def bec_haut(D, x_fin, y_bas=0):
        D.poly([(x_fin - tb * 2.4, y_bas + t), (x_fin, y_bas), (x_fin - tb * 0.15, y_bas + bk)])

    def goutte(D, x, y, r):
        """Terminaison en goutte : un ovale un peu plus haut que large."""
        D.trait([(x, y)], a=r * 0.92, b=r * 1.08)

    def panse(D, xs, ytop, ybot, xr):
        """Panse de B, D, P, R : départ du fût, demi-ellipse, retour au fût. xr = bord extérieur droit."""
        yt, yb = ytop - ey, ybot + ey
        ry, cy = (yt - yb) / 2, (yt + yb) / 2
        xa = xs + (xr - xs) * 0.32
        rx = (xr - ex) - xa
        D.trait([(xs, yt), (xa, yt)] + arc(xa, cy, rx, ry, 90, -90) + [(xs, yb)])

    def spine(D, x0, y0, x1, y1, ratio=0.25, a0=40):
        """Ligne médiane d'un S : deux arcs reliés par une diagonale (symétrie de rotation)."""
        rx = (x1 - x0) / 2 - ex
        ry = (y1 - y0) * ratio
        cx = (x0 + x1) / 2
        cyT = y1 - ey - ry
        T = arc(cx, cyT, rx, ry, a0, 216)
        R = [(x0 + x1 - p[0], y0 + y1 - p[1]) for p in T]
        D.trait(T + R[::-1])
        return T[0], R[0]

    # ---- CAPITALES ------------------------------------------------------------------------------------------
    @def_("I")
    def _(D):
        xs = sl; montant(D, xs, 0, H); pied(D, xs); tete(D, xs, H)
        return 2 * sl

    @def_("H")
    def _(D):
        W = 690 * cu; xl, xr = sl, W - sl
        for x in (xl, xr):
            montant(D, x, 0, H); pied(D, x); tete(D, x, H)
        D.rect(xl, H * 0.51 - t / 2, xr, H * 0.51 + t / 2)
        return W

    @def_("E")
    def _(D):
        W = 540 * cu; xs = sl
        montant(D, xs, 0, H); pied(D, xs, r=w / 2); tete(D, xs, H, r=w / 2)
        D.rect(xs, 0, W, t); bec_haut(D, W)
        D.rect(xs, H - t, W * 0.95, H); bec_bas(D, W * 0.95, H)
        ym, xm = H * 0.51, W * 0.80
        D.rect(xs, ym - t / 2, xm, ym + t / 2)
        D.poly([(xm - tb, ym), (xm, ym + bk * 0.45), (xm, ym - bk * 0.45)])
        return W

    @def_("F")
    def _(D):
        W = 500 * cu; xs = sl
        montant(D, xs, 0, H); pied(D, xs); tete(D, xs, H, r=w / 2)
        D.rect(xs, H - t, W, H); bec_bas(D, W, H)
        ym, xm = H * 0.49, W * 0.78
        D.rect(xs, ym - t / 2, xm, ym + t / 2)
        D.poly([(xm - tb, ym), (xm, ym + bk * 0.45), (xm, ym - bk * 0.45)])
        return W

    @def_("L")
    def _(D):
        W = 500 * cu; xs = sl
        montant(D, xs, 0, H); tete(D, xs, H); pied(D, xs, r=w / 2)
        D.rect(xs, 0, W, t); bec_haut(D, W)
        return W

    @def_("T", 0.3)
    def _(D):
        W = 580 * cu; xc = W / 2
        D.rect(0, H - t, W, H); bec_bas(D, 0, H, gauche=True); bec_bas(D, W, H)
        montant(D, xc, 0, H); pied(D, xc)
        return W

    @def_("Z", 0.6)
    def _(D):
        W = 560 * cu
        D.rect(0, H - t, W, H); bec_bas(D, 0, H, gauche=True)
        D.rect(0, 0, W, t); bec_haut(D, W)
        D.ligne((W * 0.86, H), (W * 0.12, 0), dw, 0, H)
        return W

    @def_("A", 0.15)
    def _(D):
        W = 650 * cu; xa = W / 2 - 6; xfl, xfr = sl - 6, W - sl + 6
        D.ligne((xfl, 0), (xa, H + 14), dt, 0, H + 14)
        D.ligne((xa + dw * 0.35, H + 14), (xfr, 0), dw, 0, H + 14)
        yb = H * 0.30
        D.rect(xfl + (xa - xfl) * yb / H, yb - t * 0.42, xfr - (xfr - xa - dw * 0.35) * yb / H, yb + t * 0.42)
        pied(D, xfl, ep=dt * 1.4, conges=False); pied(D, xfr, ep=dw * 1.1, conges=False)
        return W

    @def_("V", 0.15)
    def _(D):
        W = 650 * cu; xa = W / 2 + 6
        D.ligne((sl, H), (xa - dw * 0.35, -14), dw, -14, H)
        D.ligne((xa, -14), (W - sl, H), dt, -14, H)
        tete(D, sl, H, ep=dw * 1.1, conges=False); tete(D, W - sl, H, ep=dt * 1.4, conges=False)
        return W

    @def_("W", 0.15)
    def _(D):
        W = 940 * cu; q = W / 4
        D.ligne((sl, H), (q + 4 - dw * 0.3, -12), dw, -12, H)
        D.ligne((q + 4, -12), (2 * q, H * 0.92), dt, -12, H)
        D.ligne((2 * q - 10, H), (3 * q - 4 - dw * 0.3, -12), dw, -12, H)
        D.ligne((3 * q - 4, -12), (W - sl, H), dt, -12, H)
        tete(D, sl, H, ep=dw * 1.1, conges=False); tete(D, W - sl, H, ep=dt * 1.4, conges=False); tete(D, 2 * q - 10, H, l=sl * 0.8, r=sl * 0.8, ep=dw, conges=False)
        return W

    @def_("M", 0.8)
    def _(D):
        W = 820 * cu; xl, xr = sl, W - sl; xm = W / 2; ep = max(dt, t * 1.1)
        montant(D, xl, 0, H, ep); pied(D, xl, ep=ep); tete(D, xl, H, r=ep / 2 + 4, ep=ep)
        montant(D, xr, 0, H); pied(D, xr); tete(D, xr, H, l=w / 2)
        D.ligne((xl, H), (xm, -10), dw, -10, H)
        D.ligne((xm, -10), (xr, H), dt, -10, H)
        return W

    @def_("N", 0.8)
    def _(D):
        W = 700 * cu; xl, xr = sl, W - sl; ep = max(dt, t * 1.1)
        montant(D, xl, 0, H, ep); pied(D, xl, ep=ep); tete(D, xl, H, r=ep / 2, ep=ep)
        montant(D, xr, -10, H, ep); tete(D, xr, H, ep=ep)
        D.ligne((xl, H), (xr, -10), dw, -10, H)
        return W

    @def_("K", 0.5)
    def _(D):
        W = 640 * cu; xs = sl
        montant(D, xs, 0, H); pied(D, xs); tete(D, xs, H)
        ym = H * 0.36
        bras0, bras1 = (xs, ym), (W - sl, H)
        D.ligne(bras0, bras1, dt, 0, H, ext0=False)                  # le bras naît dans le fût
        branche(D, (W - sl * 0.7, 0), dw, bras0, bras1, 0, u=0.56)  # la jambe naît dans le bras
        tete(D, W - sl, H, ep=dt * 1.4, conges=False); pied(D, W - sl * 0.7, ep=dw * 1.1, conges=False)
        return W

    @def_("X", 0.4)
    def _(D):
        W = 640 * cu
        D.ligne((sl, H), (W - sl, 0), dw, 0, H)
        D.ligne((W - sl, H), (sl, 0), dt, 0, H)
        tete(D, sl, H, ep=dw * 1.1, conges=False); pied(D, W - sl, ep=dw * 1.1, conges=False)
        tete(D, W - sl, H, ep=dt * 1.4, conges=False); pied(D, sl, ep=dt * 1.4, conges=False)
        return W

    @def_("Y", 0.15)
    def _(D):
        W = 620 * cu; xc = W / 2; yj = H * 0.44
        D.ligne((sl, H), (xc, yj), dw, None, H, ext1=False)
        D.ligne((W - sl, H), (xc + w * 0.2, yj), dt, None, H, ext1=False)
        montant(D, xc, 0, yj + 24); pied(D, xc)
        tete(D, sl, H, ep=dw * 1.1, conges=False); tete(D, W - sl, H, ep=dt * 1.4, conges=False)
        return W

    @def_("O")
    def _(D):
        W = 700 * cu
        D.anneau(0, -ov, W, H + ov)
        return W

    @def_("Q")
    def _(D):
        W = 700 * cu
        D.anneau(0, -ov, W, H + ov)
        # queue : une seule forme, courbe, mince au départ (dans la lettre) et plus pleine vers l'extérieur
        e0, e1 = max(dt * 0.8, 22), max(dt * 1.7, 44)
        P0, P1, P2 = (W * 0.40, ey + 14), (W * 0.66, -70), (W * 1.00, -118)
        gauche, droite = [], []
        for k in range(25):
            u = k / 24
            x = (1 - u) ** 2 * P0[0] + 2 * u * (1 - u) * P1[0] + u * u * P2[0]
            y = (1 - u) ** 2 * P0[1] + 2 * u * (1 - u) * P1[1] + u * u * P2[1]
            dx = 2 * (1 - u) * (P1[0] - P0[0]) + 2 * u * (P2[0] - P1[0])
            dy = 2 * (1 - u) * (P1[1] - P0[1]) + 2 * u * (P2[1] - P1[1])
            L = math.hypot(dx, dy); e = (e0 + (e1 - e0) * u ** 1.3) / 2
            gauche.append((x - dy / L * e, y + dx / L * e)); droite.append((x + dy / L * e, y - dx / L * e))
        D.poly(gauche + droite[::-1])
        return W

    @def_("C")
    def _(D):
        W = 630 * cu
        rx, ry = W / 2 - ex, (H + 2 * ov) / 2 - ey
        D.trait(arc(W / 2, H / 2, rx, ry, 48, 318))
        x, y = pol(W / 2, H / 2, rx, ry, 48)
        D.rect(x + ex * 0.55 - t, y - bk * 0.95, x + ex * 0.55, y + ey * 0.6)      # empattement vertical (bec)
        return W

    @def_("G")
    def _(D):
        W = 680 * cu
        cx, cy = W / 2, H / 2
        rx, ry = W / 2 - ex, (H + 2 * ov) / 2 - ey
        fin = 344
        D.trait(arc(cx, cy, rx, ry, 48, fin))                         # le C ouvert : l'arc remonte vers le fût
        x, y = pol(cx, cy, rx, ry, 48)
        D.rect(x + ex * 0.55 - t, y - bk * 0.95, x + ex * 0.55, y + ey * 0.6)       # bec du haut, comme le C
        xe, ye = pol(cx, cy, rx, ry, fin)
        ys = H * 0.47; ef = w * 0.95
        xr = xe + ef * 0.2
        montant(D, xr, ye - 30, ys, ef)                                              # fût droit, noyé dans la panse
        D.rect(xr - ef / 2 - se * 1.2, ys - ts, xr + ef / 2, ys)                     # barre : empattement tourné vers la gauche
        return W

    @def_("D")
    def _(D):
        W = 700 * cu; xs = sl
        montant(D, xs, 0, H); pied(D, xs, r=w / 2); tete(D, xs, H, r=w / 2)
        panse(D, xs, H, 0, W)
        return W

    @def_("B")
    def _(D):
        W = 590 * cu; xs = sl; ym = H * 0.53
        montant(D, xs, 0, H); pied(D, xs, r=w / 2); tete(D, xs, H, r=w / 2)
        panse(D, xs, H, ym - ey, W * 0.88)
        panse(D, xs, ym + ey, 0, W)
        return W

    @def_("P")
    def _(D):
        W = 560 * cu; xs = sl
        montant(D, xs, 0, H); pied(D, xs); tete(D, xs, H, r=w / 2)
        panse(D, xs, H, H * 0.40, W)
        return W

    @def_("R")
    def _(D):
        W = 620 * cu; xs = sl; yb = H * 0.42
        montant(D, xs, 0, H); pied(D, xs); tete(D, xs, H, r=w / 2)
        panse(D, xs, H, yb, W * 0.90)
        D.ligne((W * 0.42, yb + t * 0.4), (W - se * 0.9, 0), dw * 0.9, 0, yb + t * 0.4, ext0=True)   # le haut de la jambe est coupé à plat, noyé dans la panse
        D.rect(W - se * 0.9 - dw * 0.2, 0, W, ts)
        return W

    @def_("S")
    def _(D):
        W = 500 * cu
        spine(D, 0, -ov, W, H + ov, ratio=0.245, a0=30)
        return W

    @def_("J", 0.6)
    def _(D):
        W = 380 * cu; xj = W - sl
        rxh, ryh = W * 0.36, 120
        cy = -110 + ey + ryh
        montant(D, xj, cy - 10, H); tete(D, xj, H)
        cj = xj - rxh + (w / 2 - ex)                                     # le bord extérieur de la courbe prolonge exactement le fût
        D.trait(arc(cj, cy, rxh, ryh, 4, -150))
        x, y = pol(cj, cy, rxh, ryh, -150)
        goutte(D, x + w * 0.02, y + w * 0.16, w * 0.34)                  # petite goutte au lieu du bout de plume brut
        return W

    @def_("U")
    def _(D):
        W = 690 * cu; xl, xr = sl, W - sl
        ry = H * 0.27; cy = -ov + ey + ry
        ep_d = max(dt, t * 1.1)
        montant(D, xl, cy, H); tete(D, xl, H)
        montant(D, xr, 0, H, ep_d); tete(D, xr, H, ep=ep_d)
        # La panse est dessinée comme un croissant exact : un bord extérieur elliptique et une épaisseur
        # qui varie avec l'angle (pleine en bas à gauche, déliée en remontant à droite : l'axe oblique).
        x0, x1 = xl - w / 2, xr + ep_d / 2
        cx, rx, ryo = (x0 + x1) / 2, (x1 - x0) / 2, cy + ov
        prof = [(180, w), (235, w * 0.96), (275, w * 0.72), (320, ep_d * 1.25), (360, ep_d)]

        def ep(a):
            for (a0, e0), (a1, e1) in zip(prof, prof[1:]):
                if a <= a1:
                    return e0 + (e1 - e0) * (a - a0) / (a1 - a0)
        dehors, dedans = [], []
        for k in range(61):
            a = 180 + 3 * k; c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
            px, py = cx + rx * c, cy + ryo * sn
            nx, ny = c / rx, sn / ryo; nn = math.hypot(nx, ny)
            dehors.append((px, py)); dedans.append((px - ep(a) * nx / nn, py - ep(a) * ny / nn))
        D.poly(dehors + dedans[::-1])
        D.rect(xl - w / 2, cy - 4, xl + w / 2, cy + 60)                    # raccord net avec le fût gauche
        D.rect(xr - ep_d / 2, 0, xr + se * 0.7, ts)                        # petit éperon
        return W

    # ---- MINUSCULES -----------------------------------------------------------------------------------------
    r_pt = w * 0.60

    def point(D, x, y, r=None):
        r = r_pt if r is None else r
        D.trait([(x, y)], a=r, b=r)

    y_point = XH + (ASC - XH) * 0.64

    @def_("l")
    def _(D):
        xs = sl; tige(D, xs, 0, ASC); pied(D, xs)
        return 2 * sl

    @def_("i")
    def _(D):
        xs = sl; tige(D, xs, 0, XH); pied(D, xs)
        point(D, xs + 4, y_point)
        return 2 * sl

    @def_("dotlessi")
    def _(D):
        xs = sl; tige(D, xs, 0, XH); pied(D, xs)
        return 2 * sl

    @def_("j")
    def _(D):
        xj = sl + 30
        rxh, ryh = 90, 85
        cy = -DS + ey + ryh
        tige(D, xj, cy - 10, XH)
        cj = xj - rxh + (w / 2 - ex)
        D.trait(arc(cj, cy, rxh, ryh, 4, -160))
        goutte(D, cj - rxh + 16, cy - ryh * 0.30, w * 0.40)
        point(D, xj + 4, y_point)
        D.chasse = (xj - w / 2 - se * 1.25, xj + w / 2)
        return xj + sl

    @def_("o")
    def _(D):
        W = 470 * cu
        D.anneau(0, -ov, W, XH + ov)
        return W

    @def_("c")
    def _(D):
        W = 400 * cu
        rx, ry = W / 2 - ex, (XH + 2 * ov) / 2 - ey
        D.trait(arc(W / 2, XH / 2, rx, ry, 42, 318))
        x, y = pol(W / 2, XH / 2, rx, ry, 42)
        goutte(D, x - w * 0.10, y - w * 0.12, w * 0.46)
        return W

    def dessin_e(D, W):
        rx, ry = W / 2 - ex, (XH + 2 * ov) / 2 - ey
        yb = XH * 0.57                                   # œil petit et haut : signature Garamond
        D.trait(arc(W / 2, XH / 2, rx, ry, 8, 322))
        D.rect(ex * 0.6, yb - t * 0.42, W - ex * 1.2, yb + t * 0.42)

    @def_("e")
    def _(D):
        W = 420 * cu
        dessin_e(D, W)
        return W

    def dessin_a(D, W, pied_droit=True):
        """a à deux étages : panse basse, fût droit, et un arc en haut qui finit en goutte."""
        xs = W - sl * 0.8
        yp = XH * 0.58                                   # haut de la panse
        D.anneau(0, -ov, xs + w / 2, yp)
        montant(D, xs, 0, XH * 0.70)
        rxa, rya = (xs - w * 0.55) / 2 + 6, XH * 0.30
        cya = XH + ov - ey - rya
        D.trait(arc(xs - rxa, cya, rxa, rya, -10, 150))
        x, y = pol(xs - rxa, cya, rxa, rya, 150)
        goutte(D, x + w * 0.08, y - w * 0.18, w * 0.44)
        if pied_droit:
            D.trait([(xs, ts), (xs + se * 0.9, ey * 0.7)])        # petite queue vers la droite
        return xs

    @def_("a")
    def _(D):
        W = 430 * cu
        dessin_a(D, W)
        return W

    @def_("b")
    def _(D):
        W = 480 * cu; xs = sl
        tige(D, xs, 0, ASC)
        D.anneau(xs - w / 2, -ov, W, XH + ov)
        return W

    @def_("d")
    def _(D):
        W = 490 * cu; xs = W - sl
        tige(D, xs, 0, ASC); pied(D, xs, l=w / 2)
        D.anneau(0, -ov, xs + w / 2, XH + ov)
        return W

    @def_("p")
    def _(D):
        W = 490 * cu; xs = sl
        tige(D, xs, -DS, XH)
        D.rect(xs - sl, -DS, xs + sl, -DS + ts)
        conge(D, xs - w / 2, -DS + ts, -1, 1); conge(D, xs + w / 2, -DS + ts, 1, 1)
        D.anneau(xs - w / 2, -ov, W, XH + ov)
        return W

    @def_("q")
    def _(D):
        W = 490 * cu; xs = W - sl
        montant(D, xs, -DS, XH + ov)
        D.rect(xs - sl, -DS, xs + sl, -DS + ts)
        conge(D, xs - w / 2, -DS + ts, -1, 1); conge(D, xs + w / 2, -DS + ts, 1, 1)
        D.anneau(0, -ov, xs + w / 2, XH + ov)
        return W

    @def_("g")
    def _(D):
        """g à deux boucles (« binoculaire ») : petite panse, lien, grande boucle sous la ligne, oreille."""
        W = 470 * cu
        x1 = W * 0.80
        yb0 = XH * 0.30
        D.anneau(W * 0.06, yb0, x1, XH + ov)                               # panse du haut
        D.rect(x1 - w * 0.55, XH - t * 0.9, W, XH + ov * 0.5)              # oreille
        goutte(D, W - w * 0.15, XH - t * 0.2, w * 0.30)
        cxl, ryl = W * 0.30, XH * 0.19
        D.trait(arc(cxl + W * 0.05, yb0 - ryl * 0.1, W * 0.20, ryl, 225, 290) + [(W * 0.72, yb0 - ryl * 1.05)])   # lien
        D.anneau(-W * 0.02, -DS - ov, W * 0.98, yb0 - ryl * 1.05 + ey)     # grande boucle du bas
        return W

    def arche(D, xs, xr):
        rx = (xr - xs) / 2; ry = XH * 0.32
        cy = XH + ov * 0.3 - ey - ry
        D.trait(arc(xs + rx, cy, rx, ry, 158, -12))     # -12° : l'arc plonge dans le fût, la jonction disparaît
        return cy

    @def_("n")
    def _(D):
        W = 500 * cu; xs = sl; xr = W - sl
        tige(D, xs, 0, XH); pied(D, xs)
        cy = arche(D, xs, xr)
        montant(D, xr, 0, cy); pied(D, xr)
        return W

    @def_("h")
    def _(D):
        W = 500 * cu; xs = sl; xr = W - sl
        tige(D, xs, 0, ASC); pied(D, xs)
        cy = arche(D, xs, xr)
        montant(D, xr, 0, cy); pied(D, xr)
        return W

    @def_("m")
    def _(D):
        W = 770 * cu; xs = sl; xm = W / 2; xr = W - sl
        tige(D, xs, 0, XH); pied(D, xs)
        cy = arche(D, xs, xm); montant(D, xm, 0, cy); pied(D, xm)
        arche(D, xm, xr); montant(D, xr, 0, cy); pied(D, xr)
        return W

    @def_("r", 0.7)
    def _(D):
        W = 340 * cu; xs = sl
        tige(D, xs, 0, XH); pied(D, xs, r=sl * 1.25)
        rx = (W - xs) * 0.78; ry = XH * 0.30; cy = XH + ov * 0.3 - ey - ry
        D.trait(arc(xs + rx, cy, rx, ry, 158, 72))
        x, y = pol(xs + rx, cy, rx, ry, 72)
        goutte(D, x + w * 0.02, y - w * 0.22, w * 0.44)
        return W

    @def_("u")
    def _(D):
        W = 500 * cu; xl, xr = sl, W - sl
        ry = XH * 0.32; cy = -ov + ey + ry
        tige(D, xl, cy, XH)
        D.trait(arc((xl + xr) / 2, cy, (xr - xl) / 2, ry, 168, 338))
        tige(D, xr, 0, XH); pied(D, xr, l=w / 2)
        return W

    @def_("f", 0.4)
    def _(D):
        W = 320 * cu; xs = sl + 10
        rx, ry = 120, 95
        montant(D, xs, 0, ASC - ry); pied(D, xs, r=sl * 1.15)
        D.trait(arc(xs + rx, ASC - ey - ry, rx, ry, 192, 40))
        x, y = pol(xs + rx, ASC - ey - ry, rx, ry, 40)
        goutte(D, x - w * 0.06, y - w * 0.12, w * 0.42)
        D.rect(xs - sl * 1.05, XH - t, xs + sl * 1.25, XH)
        D.chasse = (xs - sl, xs + sl * 1.25)
        return W

    @def_("t", 0.6)
    def _(D):
        W = 320 * cu; xs = sl + 10
        yh = XH * 1.20
        montant(D, xs, XH * 0.28, yh)
        D.poly([(xs - w / 2, yh), (xs + w / 2, yh), (xs + w / 2, yh + w * 0.75)])           # pointe en biseau
        D.trait([(xs, XH * 0.28)] + arc(xs + 80, XH * 0.28, 80, XH * 0.28 - ey + ov, 180, 295)[1:])
        D.rect(xs - sl * 1.0, XH - t, xs + sl * 1.2, XH)
        return W

    @def_("k", 0.5)
    def _(D):
        W = 470 * cu; xs = sl
        tige(D, xs, 0, ASC); pied(D, xs)
        ym = XH * 0.36
        bras0, bras1 = (xs, ym), (W - sl, XH)
        D.ligne(bras0, bras1, dt, 0, XH, ext0=False)
        branche(D, (W - sl * 0.75, 0), dw * 0.9, bras0, bras1, 0, u=0.56)
        tete(D, W - sl, XH, ep=dt * 1.4, conges=False); pied(D, W - sl * 0.75, ep=dw, conges=False)
        return W

    @def_("v", 0.2)
    def _(D):
        W = 470 * cu; xa = W / 2 + 4
        D.ligne((sl, XH), (xa - dw * 0.3, -8), dw * 0.9, -8, XH)
        D.ligne((xa, -8), (W - sl, XH), dt, -8, XH)
        tete(D, sl, XH, ep=dw, conges=False); tete(D, W - sl, XH, ep=dt * 1.4, conges=False)
        return W

    @def_("w", 0.2)
    def _(D):
        W = 690 * cu; q = W / 4
        D.ligne((sl, XH), (q + 4 - dw * 0.3, -8), dw * 0.9, -8, XH)
        D.ligne((q + 4, -8), (2 * q, XH * 0.94), dt, -8, XH)
        D.ligne((2 * q - 8, XH), (3 * q - 4 - dw * 0.3, -8), dw * 0.9, -8, XH)
        D.ligne((3 * q - 4, -8), (W - sl, XH), dt, -8, XH)
        tete(D, sl, XH, ep=dw, conges=False); tete(D, W - sl, XH, ep=dt * 1.4, conges=False)
        return W

    @def_("x", 0.4)
    def _(D):
        W = 470 * cu
        D.ligne((sl, XH), (W - sl, 0), dw * 0.9, 0, XH)
        D.ligne((W - sl, XH), (sl, 0), dt, 0, XH)
        tete(D, sl, XH, ep=dw, conges=False); pied(D, W - sl, ep=dw, conges=False)
        tete(D, W - sl, XH, ep=dt * 1.4, conges=False); pied(D, sl, ep=dt * 1.4, conges=False)
        return W

    @def_("y", 0.2)
    def _(D):
        W = 470 * cu
        haut, bas = (W - sl, XH), (W * 0.20, -DS * 0.80)
        x_base = haut[0] + (bas[0] - haut[0]) * XH / (XH + DS * 0.80)
        D.ligne((sl, XH), (x_base, 0), dw * 0.9, 0, XH)
        D.ligne(haut, bas, dt * 1.2, None, XH, ext1=False)
        fin = (bas[0] - 52, -DS + 34)
        D.trait([(bas[0] + 6, bas[1] + 10), (bas[0] - 20, -DS + 22), fin], a=dt * 0.6, b=dt * 0.6)
        goutte(D, fin[0], fin[1] + 6, w * 0.38)
        tete(D, sl, XH, ep=dw, conges=False); tete(D, W - sl, XH, ep=dt * 1.4, conges=False)
        return W

    @def_("z", 0.5)
    def _(D):
        W = 420 * cu
        D.rect(0, XH - t, W, XH); bec_bas(D, 0, XH, gauche=True)
        D.rect(0, 0, W, t); bec_haut(D, W)
        D.ligne((W * 0.86, XH), (W * 0.12, 0), dw * 0.8, 0, XH)
        return W

    @def_("s")
    def _(D):
        W = 360 * cu
        spine(D, 0, -ov, W, XH + ov, ratio=0.25, a0=30)
        return W

    # ---- LIGATURES ------------------------------------------------------------------------------------------
    @def_("ae")
    def _(D):
        """æ : le a, et le e posé sur son fût (un seul trait vertical pour deux lettres)."""
        Wa = 430 * cu
        xs = dessin_a(D, Wa, pied_droit=False)
        D.ox = xs - w / 2
        dessin_e(D, 420 * cu)
        D.ox = 0
        return xs - w / 2 + 420 * cu

    @def_("AE", 0.3)
    def _(D):
        """Æ : la jambe fine du A monte jusqu'au fût du E, qui remplace la jambe épaisse."""
        We = 540 * cu
        xg = sl - 6
        xE = xg + 0.36 * H * cu
        D.ligne((xg, 0), (xE - w * 0.3, H), dt, 0, H)
        pied(D, xg, ep=dt * 1.4, conges=False)
        yb = H * 0.30
        D.rect(xg + (xE - w * 0.3 - xg) * yb / H, yb - t * 0.42, xE, yb + t * 0.42)
        montant(D, xE, 0, H); pied(D, xE, r=w / 2)
        fin = xE + We - sl
        D.rect(xE - w * 0.3 - dt, H - t, fin * 0.97, H); bec_bas(D, fin * 0.97, H)
        D.rect(xE, 0, fin, t); bec_haut(D, fin)
        ym, xm = H * 0.51, xE + (We * 0.80 - sl)
        D.rect(xE, ym - t / 2, xm, ym + t / 2)
        D.poly([(xm - tb, ym), (xm, ym + bk * 0.45), (xm, ym - bk * 0.45)])
        return fin

    # ---- CHIFFRES (alignés : pour les prix) -----------------------------------------------------------------
    @def_("zero")
    def _(D):
        W = 500 * cu
        D.anneau(0, -ov, W, H + ov)
        return W

    @def_("one", 0.6)
    def _(D):
        W = 380 * cu; xs = W * 0.58
        montant(D, xs, 0, H); pied(D, xs, l=sl * 1.05, r=sl * 1.05)
        D.ligne((xs - 4, H), (xs - W * 0.40, H * 0.80), dt * 1.2, None, H, ext0=False)
        return W

    @def_("two")
    def _(D):
        W = 490 * cu
        rx, ry = W / 2 - ex, H * 0.25
        cy = H - ey - ry
        D.trait(arc(W / 2, cy, rx, ry, 165, -36) + [(ex + 10, t)])
        D.rect(0, 0, W, t); bec_haut(D, W)
        x, y = pol(W / 2, cy, rx, ry, 165)
        goutte(D, x + w * 0.10, y - w * 0.16, w * 0.42)
        return W

    @def_("three")
    def _(D):
        W = 480 * cu; ym = H * 0.54
        ryT = (H - ey - ym) / 2 + 2
        ryB = (ym - (-ov + ey)) / 2
        D.trait(arc(W / 2 - 10, H - ey - ryT, (W / 2 - ex) * 0.88, ryT, 152, -90))
        D.trait(arc(W / 2, -ov + ey + ryB, W / 2 - ex, ryB, 90, -152))
        x, y = pol(W / 2 - 10, H - ey - ryT, (W / 2 - ex) * 0.88, ryT, 152)
        goutte(D, x + w * 0.08, y - w * 0.14, w * 0.38)
        x, y = pol(W / 2, -ov + ey + ryB, W / 2 - ex, ryB, -152)
        goutte(D, x + w * 0.08, y + w * 0.14, w * 0.38)
        return W

    @def_("four", 0.6)
    def _(D):
        W = 520 * cu; xs = W * 0.68; yb = H * 0.30
        montant(D, xs, 0, H); pied(D, xs, l=sl * 1.05, r=sl * 1.05)
        D.ligne((xs, H), (0.03 * W + dw * 0.3, yb), dt * 1.2, None, H, ext0=True, ext1=False)
        D.rect(0, yb - t / 2, W, yb + t / 2)
        return W

    @def_("five")
    def _(D):
        W = 480 * cu; yt = H * 0.60
        rx = W / 2 - ex; ry = (yt - (-ov + ey)) / 2; cy = -ov + ey + ry
        xs, ys = pol(W / 2, cy, rx, ry, 150)                      # le fût s'arrête là où commence la panse : un seul geste
        D.rect(xs - w * 0.4, H - t, W * 0.90, H)
        montant(D, xs, ys - 6, H, w * 0.7)
        D.trait(arc(W / 2, cy, rx, ry, 150, -150))
        x, y = pol(W / 2, cy, rx, ry, -150)
        goutte(D, x + w * 0.04, y + w * 0.1, w * 0.36)
        return W

    @def_("six")
    def _(D):
        W = 500 * cu
        D.anneau(0, -ov, W, H * 0.62)
        D.trait(arc(W / 2, H / 2, W / 2 - ex, (H + 2 * ov) / 2 - ey, 62, 214))
        return W

    @def_("nine")
    def _(D):
        W = 500 * cu
        D.anneau(0, -ov, W, H * 0.62)
        D.trait(arc(W / 2, H / 2, W / 2 - ex, (H + 2 * ov) / 2 - ey, 62, 214))
        D.tourne180(W, H)
        return W

    @def_("seven", 0.6)
    def _(D):
        W = 480 * cu
        D.rect(0, H - t, W, H); bec_bas(D, 0, H, gauche=True)
        D.ligne((W * 0.94, H), (W * 0.32, 0), dw * 0.9, 0, H)
        return W

    @def_("eight")
    def _(D):
        W = 480 * cu
        D.anneau(W * 0.08, H * 0.50, W * 0.92, H + ov)
        D.anneau(0, -ov, W, H * 0.56)
        return W

    # ---- PONCTUATION ----------------------------------------------------------------------------------------
    @def_("period")
    def _(D):
        point(D, r_pt, r_pt); return 2 * r_pt

    def virgule(D, y):
        point(D, r_pt, y + r_pt)
        D.poly([(r_pt + r_pt * 0.9, y + r_pt), (r_pt - r_pt * 0.2, y), (r_pt - r_pt * 1.1, y - r_pt * 2.4), (r_pt + r_pt * 0.3, y - r_pt * 0.8)])

    @def_("comma")
    def _(D):
        virgule(D, 0); return 2 * r_pt

    @def_("colon")
    def _(D):
        point(D, r_pt, r_pt); point(D, r_pt, XH - r_pt); return 2 * r_pt

    @def_("semicolon")
    def _(D):
        point(D, r_pt, XH - r_pt); virgule(D, 0); return 2 * r_pt

    @def_("periodcentered")
    def _(D):
        point(D, r_pt, XH * 0.52); return 2 * r_pt

    @def_("exclam")
    def _(D):
        xc = r_pt
        D.poly([(xc - w * 0.50, H), (xc + w * 0.50, H), (xc + t * 0.35, H * 0.27), (xc - t * 0.35, H * 0.27)])
        point(D, xc, r_pt); return 2 * r_pt

    @def_("question")
    def _(D):
        W = 420 * cu; ry = H * 0.24; cy = H - ey - ry
        D.trait(arc(W / 2, cy, W / 2 - ex, ry, 165, -80) + [(W / 2 - 4, H * 0.30)])
        x, y = pol(W / 2, cy, W / 2 - ex, ry, 165)
        goutte(D, x + w * 0.10, y - w * 0.16, w * 0.40)
        point(D, W / 2 - 4, r_pt); return W

    @def_("ampersand")
    def _(D):
        """Esperluette en un seul trait : pied droit → diagonale → boucle du haut → panse du bas → bras."""
        W = 660 * cu
        boucle = arc(W * 0.40, H * 0.77, W * 0.15, H * 0.19 - ey, 222, -48)
        panse_ = arc(W * 0.40, H * 0.29, W * 0.31, H * 0.29 - ey + ov / 2, 128, 352)
        D.trait([(W * 0.95, ey), (W * 0.84, ey)] + boucle + panse_ + [(W - ex - 6, H * 0.46)])
        D.rect(W - ex - 6 - sl * 0.7, H * 0.46 - ts / 2, W - ex - 6 + sl * 0.7, H * 0.46 + ts / 2)
        return W

    def coin(D, x):
        D.poly([(x - w * 0.45, H), (x + w * 0.45, H), (x + t * 0.3, H * 0.70), (x - t * 0.3, H * 0.70)])

    @def_("quotesingle")
    def _(D):
        coin(D, w * 0.5); return w

    @def_("quotedbl")
    def _(D):
        coin(D, w * 0.5); coin(D, w * 0.5 + w * 1.4); return w * 1.9

    @def_("quoteright")
    def _(D):
        virgule(D, H - 2 * r_pt); return 2 * r_pt

    @def_("hyphen")
    def _(D):
        W = 270 * cu; D.rect(0, XH * 0.52, W, XH * 0.52 + t * 1.2); return W

    @def_("endash")
    def _(D):
        W = 500 * cu; D.rect(0, XH * 0.52, W, XH * 0.52 + t); return W

    @def_("emdash")
    def _(D):
        W = 900 * cu; D.rect(0, XH * 0.52, W, XH * 0.52 + t); return W

    @def_("parenleft")
    def _(D):
        R = 240
        D.trait(arc(R, H * 0.38, R, H * 0.64, 128, 232))
        return R * 0.6

    @def_("parenright")
    def _(D):
        R = 240
        D.trait(arc(-R * 0.4, H * 0.38, R, H * 0.64, 52, -52))
        D.polys = [[(x + R * 0.4, y) for x, y in p] for p in D.polys]
        return R * 0.6

    @def_("slash", 0.2)
    def _(D):
        W = 380 * cu; D.ligne((0, -60), (W, H + 40), dt * 1.4, -60, H + 40); return W

    def chevron(D, x0, x1, ymid, sens):
        h = XH * 0.26
        pts = [(x1, ymid + h), (x0, ymid), (x1, ymid - h)] if sens < 0 else [(x0, ymid + h), (x1, ymid), (x0, ymid - h)]
        D.trait(pts)

    @def_("guillemotleft")
    def _(D):
        yc = XH * 0.50
        chevron(D, 30, 140, yc, -1); chevron(D, 180, 290, yc, -1); return 320

    @def_("guillemotright")
    def _(D):
        yc = XH * 0.50
        chevron(D, 30, 140, yc, 1); chevron(D, 180, 290, yc, 1); return 320

    @def_("dollar")
    def _(D):
        W = 470 * cu
        spine(D, 0, H * 0.03, W, H * 0.97, ratio=0.245)
        D.rect(W / 2 - t * 0.45, -70, W / 2 + t * 0.45, H + 70)
        return W

    @def_("Euro")
    def _(D):
        W = 600 * cu
        rx, ry = (W * 0.84) / 2 - ex, (H + 2 * ov) / 2 - ey
        D.trait(arc(W * 0.42, H / 2, rx, ry, 45, 318))
        for y in (H * 0.42, H * 0.58):
            D.rect(0, y - t * 0.4, W * 0.62, y + t * 0.4)
        return W

    @def_("space")
    def _(D):
        return P["space"]

    # ---- SYMBOLES ET SIGNES SUPPLÉMENTAIRES ------------------------------------------------------------------
    YC = XH * 0.52 + t * 0.5                       # l'axe des signes mathématiques : celui du trait d'union
    fin_t = max(t * 0.62, 17)                      # plume ronde fine pour les anneaux et petits signes

    def miroir(D, W):
        D.polys = [horaire([(W - x, y) for x, y in p]) for p in D.polys]

    def retourne(D, W):
        ys = [y for p in D.polys for _, y in p]
        D.tourne180(W, min(ys) + max(ys))

    @def_("plus")
    def _(D):
        W = 440 * cu; r = W / 2 - 40
        D.rect(40, YC - t * 0.5, W - 40, YC + t * 0.5)
        D.rect(W / 2 - t * 0.55, YC - r, W / 2 + t * 0.55, YC + r); return W

    @def_("equal")
    def _(D):
        W = 440 * cu
        for dy in (-56, 56):
            D.rect(40, YC + dy - t * 0.5, W - 40, YC + dy + t * 0.5)
        return W

    @def_("multiply")
    def _(D):
        W = 440 * cu; r = W / 2 - 70
        D.ligne((W / 2 - r, YC - r), (W / 2 + r, YC + r), dt * 1.1, ext0=False, ext1=False)
        D.ligne((W / 2 - r, YC + r), (W / 2 + r, YC - r), dt * 1.1, ext0=False, ext1=False); return W

    @def_("divide")
    def _(D):
        W = 440 * cu
        D.rect(40, YC - t * 0.5, W - 40, YC + t * 0.5)
        point(D, W / 2, YC + 100, r_pt * 0.85); point(D, W / 2, YC - 100, r_pt * 0.85); return W

    @def_("less")
    def _(D):
        W = 440 * cu; h = XH * 0.34
        D.trait([(W - 50, YC + h), (50, YC), (W - 50, YC - h)]); return W

    @def_("greater")
    def _(D):
        W = 440 * cu; h = XH * 0.34
        D.trait([(50, YC + h), (W - 50, YC), (50, YC - h)]); return W

    @def_("asterisk")
    def _(D):
        W = 330 * cu; cy = H - 150; r = 105
        for a in (90, 30, -30):
            c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
            D.ligne((W / 2 - c * r, cy - sn * r), (W / 2 + c * r, cy + sn * r), t * 1.25, ext0=False, ext1=False)
        return W

    @def_("underscore", 0.3)
    def _(D):
        W = 520 * cu; D.rect(0, -95, W, -95 + t); return W

    @def_("bar")
    def _(D):
        D.rect(0, -170, t * 1.1, H + 40); return t * 1.1

    @def_("backslash", 0.2)
    def _(D):
        W = 380 * cu; D.ligne((0, H + 40), (W, -60), dt * 1.4, -60, H + 40); return W

    @def_("bracketleft")
    def _(D):
        W = 280; e = t * 1.15
        D.rect(60, -120, 60 + e, H + 70)
        D.rect(60, H + 70 - t * 0.9, W, H + 70); D.rect(60, -120, W, -120 + t * 0.9); return W

    @def_("bracketright")
    def _(D):
        W = 280; e = t * 1.15
        D.rect(60, -120, 60 + e, H + 70)
        D.rect(60, H + 70 - t * 0.9, W, H + 70); D.rect(60, -120, W, -120 + t * 0.9)
        miroir(D, W + 60); return W

    def accolade(D, W):
        r = 70; xm = W * 0.60; ym = H * 0.5 - 25; hy = H + 70
        haut = arc(xm + r, hy - r, r, r, 90, 180) + arc(xm - r, ym + r, r, r, 0, -90) + [(W * 0.14, ym)]
        bas = [(x, 2 * ym - y) for x, y in haut]
        D.trait(haut[:1] + [(W - 40, hy)] + haut); D.trait(bas)

    @def_("braceleft")
    def _(D):
        W = 330; accolade(D, W); return W

    @def_("braceright")
    def _(D):
        W = 330; accolade(D, W); miroir(D, W); return W

    @def_("asciitilde")
    def _(D):
        W = 480 * cu
        D.trait([(60 + (W - 120) * u / 24, YC + 42 * math.sin(2 * math.pi * u / 24)) for u in range(25)]); return W

    @def_("asciicircum")
    def _(D):
        W = 440 * cu
        D.trait([(60, H - 190), (W / 2, H - 10), (W - 60, H - 190)]); return W

    @def_("degree")
    def _(D):
        D.trait(arc(75, H - 85, 62, 62, 0, 360), a=fin_t, b=fin_t, n=14); return 150

    @def_("percent")
    def _(D):
        W = 780 * cu; R = 100
        D.trait(arc(R + 40, H - R - 30, R, R * 1.1, 0, 360), a=fin_t, b=fin_t, n=14)
        D.trait(arc(W - R - 40, R * 1.1 + 30, R, R * 1.1, 0, 360), a=fin_t, b=fin_t, n=14)
        D.ligne((120, -10), (W - 120, H + 10), dt * 1.2, 0, H); return W

    @def_("numbersign")
    def _(D):
        W = 560 * cu
        D.ligne((190, 0), (250, H), t * 1.25, 0, H); D.ligne((330, 0), (390, H), t * 1.25, 0, H)
        D.rect(40, H * 0.34 - t * 0.5, W - 40, H * 0.34 + t * 0.5); D.rect(40, H * 0.66 - t * 0.5, W - 40, H * 0.66 + t * 0.5)
        return W

    @def_("at")
    def _(D):
        W = 840 * cu; cx, cy = W / 2, H * 0.40
        rx, ry = W / 2 - ex, (H * 0.53) - ey
        D.trait(arc(cx, cy, rx, ry, -24, 300))                              # grand cercle, ouvert en bas à droite
        ri = H * 0.20; ca = cx - 18
        D.trait(arc(ca, cy, ri * 1.02, ri, 90, 450))                         # le petit « a » : un rond à la plume
        xt = ca + ri * 1.02                                                  # sa tige, au bord droit du rond
        montant(D, xt, cy - ri - ey * 0.3, cy + ri + ey, w * 0.8)
        xe, ye = pol(cx, cy, rx, ry, -24)
        D.trait([(xt, cy - ri), (xt + 30, cy - ri - 34), (xt + 95, cy - ri - 40), (xe - 30, ye - 6), (xe, ye)],
                a=max(w * 0.3, 16), b=max(w * 0.3, 16), n=12)                # la queue rejoint le grand cercle
        return W

    @def_("ellipsis")
    def _(D):
        g = r_pt * 2.9
        for i in range(3):
            point(D, r_pt + i * g, r_pt)
        return 2 * r_pt + 2 * g

    @def_("quoteleft")
    def _(D):
        virgule(D, H - 2 * r_pt); retourne(D, 2 * r_pt); return 2 * r_pt

    @def_("quotedblright")
    def _(D):
        for i in range(2):
            D.ox = i * r_pt * 3.4; virgule(D, H - 2 * r_pt)
        D.ox = 0; return r_pt * 5.4

    @def_("quotedblleft")
    def _(D):
        for i in range(2):
            D.ox = i * r_pt * 3.4; virgule(D, H - 2 * r_pt)
        D.ox = 0; retourne(D, r_pt * 5.4); return r_pt * 5.4

    @def_("quotesinglbase")
    def _(D):
        virgule(D, 0); return 2 * r_pt

    @def_("quotedblbase")
    def _(D):
        for i in range(2):
            D.ox = i * r_pt * 3.4; virgule(D, 0)
        D.ox = 0; return r_pt * 5.4

    @def_("guilsinglleft")
    def _(D):
        chevron(D, 30, 140, XH * 0.50, -1); return 170

    @def_("guilsinglright")
    def _(D):
        chevron(D, 30, 140, XH * 0.50, 1); return 170

    @def_("exclamdown")
    def _(D):
        G["exclam"]; xc = r_pt
        D.poly([(xc - w * 0.50, H), (xc + w * 0.50, H), (xc + t * 0.35, H * 0.27), (xc - t * 0.35, H * 0.27)])
        point(D, xc, r_pt); D.tourne180(2 * r_pt, H); return 2 * r_pt

    @def_("questiondown")
    def _(D):
        p_, W_, _, _ = G["question"]()
        D.polys += p_; D.tourne180(W_, H); return W_

    @def_("germandbls", 0.5)
    def _(D):
        """ß : un fût à ascendante, un petit ventre en haut qui revient vers le fût, un grand ventre en bas."""
        xs = sl + 10
        ym = XH * 0.56                                                      # la taille : là où les deux ventres se rejoignent
        Ru, Rl = 200 * cu, 225 * cu                                         # demi-largeurs extérieures des deux ventres
        xu = xs - w / 2 + Ru + w * 0.35                                     # le ventre du haut part du flanc droit du fût
        rxu, ryu = Ru - ex, (ASC - ym) / 2 - ey * 0.5
        yu = ASC - ey - ryu
        rxl, ryl = Rl - ex, (ym + ov) / 2 - ey * 0.5
        a_fin, a_deb = -112, 112                                             # fin du haut (revient vers le fût), début du bas
        jx, jy = pol(xu, yu, rxu, ryu, a_fin)
        xl = jx - rxl * math.cos(math.radians(a_deb)); yl = jy - ryl * math.sin(math.radians(a_deb))
        tige(D, xs, 0, ASC - 40); pied(D, xs)
        D.trait(arc(xu, yu, rxu, ryu, 168, a_fin))                           # le haut : part du fût, passe par-dessus, revient
        D.trait(arc(xl, yl, rxl, ryl, a_deb, -138))                          # le bas : repart de la taille, fait le ventre
        x_, y_ = pol(xl, yl, rxl, ryl, -138)
        goutte(D, x_ + w * 0.05, y_ + w * 0.12, w * 0.36)
        return xl + rxl + ex + 10

    @def_("oslash")
    def _(D):
        p_, W_, _, _ = G["o"]()
        D.polys += p_; D.ligne((-14, -26), (W_ + 14, XH + 26), dt * 1.1, -28, XH + 28, ext0=False, ext1=False); return W_

    @def_("Oslash")
    def _(D):
        p_, W_, _, _ = G["O"]()
        D.polys += p_; D.ligne((-14, -26), (W_ + 14, H + 26), dt * 1.2, -30, H + 30, ext0=False, ext1=False); return W_

    # ---- ACCENTS (centrés sur x = 0, posés SUR la ligne y = 0 ; construire.py les monte au-dessus de la lettre) ----
    ah = 128                                   # hauteur des accents
    tw = max(w * 0.5, 30) + 12                 # largeur du haut de l'aigu / du grave
    pied_a = max(t * 0.5, 12)                  # largeur de la pointe

    @def_("acute")
    def _(D):
        D.poly([(-44, 0), (-44 + pied_a, 0), (34 + tw, ah), (34, ah)]); return 0

    @def_("grave")
    def _(D):
        D.poly([(44, 0), (44 - pied_a, 0), (-34 - tw, ah), (-34, ah)]); return 0

    @def_("circumflex")
    def _(D):
        c0, c1 = max(t * 0.55, 15), tw * 0.9
        D.poly([(-100, 0), (0, ah), (100, 0), (100 - c0 * 1.3, 0), (0, ah - c1), (-100 + c0 * 1.3, 0)]); return 0

    @def_("dieresis")
    def _(D):
        rp = max(w * 0.42, 27); yy = rp + 8
        D.trait([(-74, yy)], a=rp, b=rp); D.trait([(74, yy)], a=rp, b=rp); return 0

    @def_("tilde")
    def _(D):
        D.trait([(-92 + 184 * u / 20, ah * 0.46 + 30 * math.sin(2 * math.pi * u / 20)) for u in range(21)],
                a=max(w * 0.28, 15), b=max(t * 0.5, 10), n=12); return 0

    @def_("ring")
    def _(D):
        D.trait(arc(0, ah * 0.5, 40, 40, 0, 360), a=max(t * 0.6, 15), b=max(t * 0.6, 15), n=14); return 0

    @def_("cedilla")
    def _(D):
        e = max(t * 0.6, 15)
        D.trait([(0, ts + 12), (0, -48)], a=e * 1.15, b=e * 1.15, n=12)                  # la tige
        D.trait(arc(-34, -48, 34, 40, 0, -165, pas=8), a=e * 1.3, b=e * 1.3, n=12)         # le crochet : il continue la tige
        x, y = pol(-34, -48, 34, 40, -165)
        D.trait([(x, y)], a=e * 1.8, b=e * 1.8, n=14)                                      # la goutte du bout
        return 0

    return G
