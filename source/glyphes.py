"""Recettes des glyphes. Une même recette sert aux deux polices (Titre et Texte) : seuls les paramètres changent
(voir fontes.py). Repère : base = 0, capitales = H, minuscules = XH, ascendantes = ASC, descendantes = -DS.
x part de 0 à l'extrémité gauche du dessin ; la marge latérale est ajoutée à la fin."""
import math
from moteur import Dessin, arc, pol


def fabriquer(P):
    H, XH, ASC, DS = P["H"], P["XH"], P["ASC"], P["DS"]
    w, t, ts = P["w"], P["t"], P["ts"]
    sl = w / 2 + P["se"]          # demi-longueur d'un empattement, mesurée depuis le centre du trait
    cu, dw, dt, ov, tb, bk = P["cu"], P["dw"], P["dt"], P["ov"], P["tb"], P["bk"]
    G = {}          # nom → (polygones, largeur du dessin, facteur de marge)

    def nouveau():
        return Dessin(P)

    def def_(nom, facteur_marge=1.0):
        def deco(f):
            def faire():
                D = nouveau()
                W = f(D)
                return D.polys, W, facteur_marge, getattr(D, "chasse", None)
            G[nom] = faire
            return f
        return deco

    # ---- briques ---------------------------------------------------------------------------------------------
    def pied(D, xs, l=None, r=None):
        D.rect(xs - (sl if l is None else l), 0, xs + (sl if r is None else r), ts)

    def tete(D, xs, y, l=None, r=None):
        D.rect(xs - (sl if l is None else l), y - ts, xs + (sl if r is None else r), y)

    def montant(D, xs, y0, y1, ep=None):
        ep = w if ep is None else ep
        D.rect(xs - ep / 2, y0, xs + ep / 2, y1)

    def bec_bas(D, x, y_haut):        # petite verticale fine qui pend d'un bras (bec)
        D.rect(x, y_haut - bk, x + tb, y_haut)

    def bec_haut(D, x, y_bas):
        D.rect(x, y_bas, x + tb, y_bas + bk)

    def panse(D, xs, ytop, ybot, xr):
        """Panse de D, P, R, B : filet horizontal depuis le montant, demi-ellipse, retour. xr = bord extérieur droit."""
        yt, yb = ytop - t / 2, ybot + t / 2
        ry, cy = (yt - yb) / 2, (yt + yb) / 2
        xa = xs + (xr - xs) * 0.30
        rx = (xr - w / 2) - xa
        D.trait([(xs, yt), (xa, yt)] + arc(xa, cy, rx, ry, 90, -90) + [(xs, yb)])

    def spine(D, x0, y0, x1, y1, ratio=0.25):
        """Ligne médiane d'un S : deux arcs reliés par une diagonale (symétrie de rotation de 180°)."""
        rx = (x1 - x0 - w) / 2
        ry = (y1 - y0) * ratio
        cx = (x0 + x1) / 2
        cyT = y1 - t / 2 - ry
        T = arc(cx, cyT, rx, ry, 38, 218)
        R = [(x0 + x1 - p[0], y0 + y1 - p[1]) for p in T]
        D.trait(T + R[::-1])

    # ---- CAPITALES -------------------------------------------------------------------------------------------
    @def_("I")
    def _(D):
        xs = sl; montant(D, xs, 0, H); pied(D, xs); tete(D, xs, H)
        return 2 * sl

    @def_("H")
    def _(D):
        W = 580 * cu; xl, xr = sl, W - sl
        for x in (xl, xr):
            montant(D, x, 0, H); pied(D, x); tete(D, x, H)
        D.rect(xl, H * 0.52 - t / 2, xr, H * 0.52 + t / 2)
        return W

    @def_("E")
    def _(D):
        W = 500 * cu; xs = sl
        montant(D, xs, 0, H)
        D.rect(xs - sl, 0, xs, ts); D.rect(xs - sl, H - ts, xs, H)
        D.rect(xs, 0, W, t); bec_haut(D, W - tb, 0)
        D.rect(xs, H - t, W, H); bec_bas(D, W - tb, H)
        ym, xm = H * 0.52, W * 0.80
        D.rect(xs, ym - t / 2, xm, ym + t / 2)
        D.rect(xm - tb, ym - bk * 0.6, xm, ym + bk * 0.6)
        return W

    @def_("AE", 0.3)
    def _(D):
        """Æ : la jambe fine du A monte jusqu'au fût du E, qui remplace la jambe épaisse."""
        We = 500 * cu
        xg = sl + 20                                   # pied de la jambe gauche
        xE = xg + 0.34 * H * cu                        # fût du E
        D.ligne((xg, 0), (xE - w * 0.3, H), dt, 0, H)
        pied(D, xg)
        yb = H * 0.27
        D.rect(xg + (xE - w * 0.3 - xg) * yb / H, yb - t / 2, xE, yb + t / 2)
        montant(D, xE, 0, H)
        D.rect(xE - sl, 0, xE, ts)
        fin = xE + We - sl
        D.rect(xE - w * 0.3 - dt, H - t, fin, H); bec_bas(D, fin - tb, H)
        D.rect(xE, 0, fin, t); bec_haut(D, fin - tb, 0)
        ym, xm = H * 0.52, xE + (We * 0.80 - sl)
        D.rect(xE, ym - t / 2, xm, ym + t / 2)
        D.rect(xm - tb, ym - bk * 0.6, xm, ym + bk * 0.6)
        return fin

    @def_("F")
    def _(D):
        W = 470 * cu; xs = sl
        montant(D, xs, 0, H); pied(D, xs); D.rect(xs - sl, H - ts, xs, H)
        D.rect(xs, H - t, W, H); bec_bas(D, W - tb, H)
        ym, xm = H * 0.52, W * 0.76
        D.rect(xs, ym - t / 2, xm, ym + t / 2)
        D.rect(xm - tb, ym - bk * 0.6, xm, ym + bk * 0.6)
        return W

    @def_("L")
    def _(D):
        W = 450 * cu; xs = sl
        montant(D, xs, 0, H); tete(D, xs, H)
        D.rect(xs - sl, 0, xs, ts)
        D.rect(xs, 0, W, t); bec_haut(D, W - tb, 0)
        return W

    @def_("T", 0.3)
    def _(D):
        W = 580 * cu; xc = W / 2
        D.rect(0, H - t, W, H); bec_bas(D, 0, H); bec_bas(D, W - tb, H)
        montant(D, xc, 0, H); pied(D, xc)
        return W

    @def_("Z", 0.6)
    def _(D):
        W = 520 * cu
        D.rect(0, H - t, W, H); bec_bas(D, 0, H)
        D.rect(0, 0, W, t); bec_haut(D, W - tb, 0)
        D.ligne((W * 0.82, H), (W * 0.16, 0), dw, 0, H)
        return W

    @def_("A", 0.2)
    def _(D):
        W = 640 * cu; xa = W / 2; xfl, xfr = sl, W - sl
        D.ligne((xfl + 20, 0), (xa - 8, H), dt, 0, H)
        D.ligne((xa + 8, H), (xfr - 20, 0), dw, 0, H)
        yb = H * 0.27
        D.rect(xfl + 20 + (xa - 8 - xfl - 20) * yb / H, yb - t / 2, xfr - 20 - (xfr - 20 - xa - 8) * yb / H, yb + t / 2)
        pied(D, xfl + 20); pied(D, xfr - 20)
        return W

    @def_("V", 0.2)
    def _(D):
        W = 640 * cu; xa = W / 2
        D.ligne((sl + 20, H), (xa - 6, 0), dw, 0, H)
        D.ligne((xa + 6, 0), (W - sl - 20, H), dt, 0, H)
        tete(D, sl + 20, H); tete(D, W - sl - 20, H)
        return W

    @def_("W", 0.2)
    def _(D):
        W = 900 * cu; q = W / 4
        D.ligne((sl + 10, H), (q + 10, 0), dw, 0, H)
        D.ligne((q + 14, 0), (2 * q, H), dt, 0, H)
        D.ligne((2 * q, H), (3 * q - 10, 0), dw, 0, H)
        D.ligne((3 * q - 6, 0), (W - sl - 10, H), dt, 0, H)
        tete(D, sl + 10, H); tete(D, W - sl - 10, H); tete(D, 2 * q, H, l=sl * 0.6, r=sl * 0.6)
        return W

    @def_("M", 0.8)
    def _(D):
        W = 780 * cu; xl, xr = sl, W - sl; xm = W / 2; ep = max(dt, t * 1.5)
        montant(D, xl, 0, H, ep); pied(D, xl); tete(D, xl, H)
        montant(D, xr, 0, H, w); pied(D, xr); tete(D, xr, H, l=sl, r=sl)
        D.ligne((xl, H), (xm, 0), dw, 0, H)
        D.ligne((xm, 0), (xr, H), dt, 0, H)
        pied(D, xm, l=sl * 0.5, r=sl * 0.5)
        return W

    @def_("N", 0.8)
    def _(D):
        W = 680 * cu; xl, xr = sl, W - sl; ep = max(dt, t * 1.5)
        montant(D, xl, 0, H, ep); pied(D, xl); tete(D, xl, H)
        montant(D, xr, 0, H, ep); tete(D, xr, H); pied(D, xr, l=sl * 0.5, r=sl * 0.5)
        D.ligne((xl, H), (xr, 0), dw, 0, H)
        return W

    @def_("K", 0.5)
    def _(D):
        W = 600 * cu; xs = sl
        montant(D, xs, 0, H); pied(D, xs); tete(D, xs, H)
        ym = H * 0.36
        D.ligne((xs, ym), (W - sl, H), dt, 0, H, ext0=False)
        D.ligne((W * 0.40, ym + (H - ym) * 0.42), (W - sl, 0), dw, 0, H, ext0=False)
        tete(D, W - sl, H); pied(D, W - sl)
        return W

    @def_("X", 0.5)
    def _(D):
        W = 620 * cu
        D.ligne((sl + 6, H), (W - sl - 6, 0), dw, 0, H)
        D.ligne((W - sl - 6, H), (sl + 6, 0), dt, 0, H)
        for x in (sl + 6, W - sl - 6):
            tete(D, x, H); pied(D, x)
        return W

    @def_("Y", 0.2)
    def _(D):
        W = 620 * cu; xc = W / 2; yj = H * 0.42
        D.ligne((sl + 6, H), (xc, yj), dw, None, H, ext1=False)
        D.ligne((W - sl - 6, H), (xc, yj), dt, None, H, ext1=False)
        montant(D, xc, 0, yj + 20); pied(D, xc)
        tete(D, sl + 6, H); tete(D, W - sl - 6, H)
        return W

    @def_("O")
    def _(D):
        W = 740 * cu
        D.anneau(0, -ov, W, H + ov)
        return W

    @def_("Q")
    def _(D):
        W = 740 * cu
        D.anneau(0, -ov, W, H + ov)
        D.ligne((W * 0.56, H * 0.14), (W * 0.92, -90), dt * 1.2, -140, None, ext0=False, ext1=False)
        return W

    @def_("C")
    def _(D):
        W = 640 * cu
        rx, ry = (W - w) / 2, (H + 2 * ov - t) / 2
        D.trait(arc(W / 2, H / 2, rx, ry, 42, 318))
        return W

    @def_("G")
    def _(D):
        W = 700 * cu
        rx, ry = (W - w) / 2, (H + 2 * ov - t) / 2
        yb = H * 0.46
        D.trait(arc(W / 2, H / 2, rx, ry, 42, 360)[:-1] + [(W - w / 2, yb), (W * 0.52, yb)])
        return W

    @def_("D")
    def _(D):
        W = 700 * cu; xs = sl
        montant(D, xs, 0, H); D.rect(xs - sl, 0, xs, ts); D.rect(xs - sl, H - ts, xs, H)
        panse(D, xs, H, 0, W)
        return W

    @def_("B")
    def _(D):
        W = 620 * cu; xs = sl; ym = H * 0.54
        montant(D, xs, 0, H); D.rect(xs - sl, 0, xs, ts); D.rect(xs - sl, H - ts, xs, H)
        panse(D, xs, H, ym - t / 2, W * 0.90)
        panse(D, xs, ym + t / 2, 0, W)
        return W

    @def_("P")
    def _(D):
        W = 580 * cu; xs = sl
        montant(D, xs, 0, H); pied(D, xs); D.rect(xs - sl, H - ts, xs, H)
        panse(D, xs, H, H * 0.38, W)
        return W

    @def_("R")
    def _(D):
        W = 620 * cu; xs = sl; yb = H * 0.40
        montant(D, xs, 0, H); pied(D, xs); D.rect(xs - sl, H - ts, xs, H)
        panse(D, xs, H, yb, W * 0.93)
        D.ligne((W * 0.42, yb - 4), (W - sl, 0), dw, 0, None, ext0=False)
        pied(D, W - sl, l=sl * 0.8, r=sl * 0.8)
        return W

    @def_("S")
    def _(D):
        W = 580 * cu
        spine(D, 0, -ov, W, H + ov)
        return W

    @def_("J")
    def _(D):
        W = 440 * cu; xj = W - sl
        rxh, ryh = W * 0.30, H * 0.17
        cy = -ov + t / 2 + ryh
        montant(D, xj, cy, H); tete(D, xj, H)
        D.trait(arc(xj - rxh, cy, rxh, ryh, 0, -170))
        return W

    @def_("U")
    def _(D):
        W = 700 * cu; xl, xr = sl, W - sl
        ry = H * 0.26; cy = -ov + t / 2 + ry
        montant(D, xl, cy, H); tete(D, xl, H)
        montant(D, xr, cy, H); tete(D, xr, H)
        D.trait(arc(W / 2, cy, (xr - xl) / 2, ry, 180, 360))
        return W

    # ---- MINUSCULES ------------------------------------------------------------------------------------------
    def drapeau(D, xs, y):            # petit empattement de tête à gauche d'un montant
        D.rect(xs - sl * 0.9, y - ts, xs + w / 2, y)

    @def_("l")
    def _(D):
        xs = sl; montant(D, xs, 0, ASC); pied(D, xs); drapeau(D, xs, ASC)
        return 2 * sl

    @def_("i")
    def _(D):
        xs = sl; montant(D, xs, 0, XH); pied(D, xs); drapeau(D, xs, XH)
        D.trait([(xs, XH + (ASC - XH) * 0.68)], a=w * 0.62, b=w * 0.62)
        return 2 * sl

    @def_("dotlessi")
    def _(D):
        xs = sl; montant(D, xs, 0, XH); pied(D, xs); drapeau(D, xs, XH)
        return 2 * sl

    @def_("j")
    def _(D):
        xj = sl + 40
        rxh, ryh = 88, 80
        cy = -DS + t / 2 + ryh
        montant(D, xj, cy, XH); drapeau(D, xj, XH)
        D.trait(arc(xj - rxh, cy, rxh, ryh, 0, -165))
        D.trait([(xj, XH + (ASC - XH) * 0.68)], a=w * 0.62, b=w * 0.62)
        D.chasse = (xj - sl * 0.9, xj + w / 2)        # le crochet du bas passe sous la lettre précédente
        return xj + sl

    @def_("o")
    def _(D):
        W = 500 * cu
        D.anneau(0, -ov, W, XH + ov)
        return W

    @def_("c")
    def _(D):
        W = 440 * cu
        rx, ry = (W - w) / 2, (XH + 2 * ov - t) / 2
        D.trait(arc(W / 2, XH / 2, rx, ry, 42, 318))
        return W

    @def_("e")
    def _(D):
        W = 470 * cu
        rx, ry = (W - w) / 2, (XH + 2 * ov - t) / 2
        yb = XH * 0.47
        D.trait([(w / 2 + 10, yb), (W - w / 2, yb)] + arc(W / 2, XH / 2, rx, ry, 0, 322)[1:])
        return W

    @def_("b")
    def _(D):
        W = 500 * cu; xs = sl
        montant(D, xs, 0, ASC); drapeau(D, xs, ASC); D.rect(xs - sl, 0, xs, ts)
        D.anneau(xs - w / 2, -ov, W, XH + ov)
        return W

    @def_("d")
    def _(D):
        W = 500 * cu; xs = W - sl
        montant(D, xs, 0, ASC); tete(D, xs, ASC, l=sl * 0.9, r=w / 2); D.rect(xs, 0, xs + sl, ts)
        D.anneau(0, -ov, xs + w / 2, XH + ov)
        return W

    @def_("p")
    def _(D):
        W = 500 * cu; xs = sl
        montant(D, xs, -DS, XH); drapeau(D, xs, XH); D.rect(xs - sl, -DS, xs + sl, -DS + ts)
        D.anneau(xs - w / 2, -ov, W, XH + ov)
        return W

    @def_("q")
    def _(D):
        W = 500 * cu; xs = W - sl
        montant(D, xs, -DS, XH); tete(D, xs, XH, l=sl * 0.9, r=w / 2); D.rect(xs - sl, -DS, xs + sl, -DS + ts)
        D.anneau(0, -ov, xs + w / 2, XH + ov)
        return W

    @def_("a")
    def _(D):
        W = 500 * cu; xs = W - sl
        D.anneau(0, -ov, xs + w / 2, XH + ov)
        montant(D, xs, 0, XH); tete(D, xs, XH, l=sl * 0.9, r=w / 2); D.rect(xs, 0, xs + sl, ts)
        return W

    @def_("ae")
    def _(D):
        """æ : la panse du a, son fût… et le e posé SUR ce fût (un seul trait vertical pour deux lettres)."""
        W = 500 * cu; xs = W - sl
        D.anneau(0, -ov, xs + w / 2, XH + ov)
        montant(D, xs, 0, XH); tete(D, xs, XH, l=sl * 0.9, r=w / 2)        # pas d'empattement de pied : le e prend le relais
        D.ox = xs - w / 2                                                  # le flanc gauche du e = le fût du a
        We = 470 * cu
        rx, ry = (We - w) / 2, (XH + 2 * ov - t) / 2
        yb = XH * 0.47
        D.trait([(w / 2 + 10, yb), (We - w / 2, yb)] + arc(We / 2, XH / 2, rx, ry, 0, 322)[1:])
        D.ox = 0
        return xs - w / 2 + We

    @def_("g")
    def _(D):
        W = 500 * cu; xs = W - sl
        D.anneau(0, -ov, xs + w / 2, XH + ov)
        rxh, ryh = (xs - 10) * 0.52, 92
        cy = -DS + t / 2 + ryh
        montant(D, xs, cy, XH); tete(D, xs, XH, l=sl * 0.9, r=w / 2)
        D.trait(arc(xs - rxh, cy, rxh, ryh, 0, -172))
        return W

    @def_("n")
    def _(D):
        W = 500 * cu; xs = sl
        montant(D, xs, 0, XH); pied(D, xs); drapeau(D, xs, XH)
        xr = W - sl
        rx = (xr - xs) / 2; ry = XH * 0.30
        cy = XH - t / 2 - ry
        D.trait(arc(xs + rx, cy, rx, ry, 180, 0))
        montant(D, xr, 0, cy); pied(D, xr)
        return W

    @def_("h")
    def _(D):
        W = 500 * cu; xs = sl
        montant(D, xs, 0, ASC); pied(D, xs); drapeau(D, xs, ASC)
        xr = W - sl
        rx = (xr - xs) / 2; ry = XH * 0.30
        cy = XH - t / 2 - ry
        D.trait(arc(xs + rx, cy, rx, ry, 180, 0))
        montant(D, xr, 0, cy); pied(D, xr)
        return W

    @def_("m")
    def _(D):
        W = 780 * cu; xs = sl; xm = W / 2; xr = W - sl
        montant(D, xs, 0, XH); pied(D, xs); drapeau(D, xs, XH)
        rx = (xm - xs) / 2; ry = XH * 0.30; cy = XH - t / 2 - ry
        D.trait(arc(xs + rx, cy, rx, ry, 180, 0))
        montant(D, xm, 0, cy); pied(D, xm)
        D.trait(arc(xm + rx, cy, rx, ry, 180, 0))
        montant(D, xr, 0, cy); pied(D, xr)
        return W

    @def_("r")
    def _(D):
        W = 340 * cu; xs = sl
        montant(D, xs, 0, XH); pied(D, xs); drapeau(D, xs, XH)
        rx = (W - xs) * 0.9; ry = XH * 0.30; cy = XH - t / 2 - ry
        D.trait(arc(xs + rx, cy, rx, ry, 180, 80))
        D.trait([(xs + rx * 0.85, XH - t / 2)], a=w * 0.5, b=w * 0.5)
        return W

    @def_("u")
    def _(D):
        W = 500 * cu; xl, xr = sl, W - sl
        ry = XH * 0.30; cy = -ov + t / 2 + ry
        montant(D, xl, cy, XH); drapeau(D, xl, XH)
        D.trait(arc((xl + xr) / 2, cy, (xr - xl) / 2, ry, 180, 360))
        montant(D, xr, 0, XH); drapeau(D, xr, XH); D.rect(xr, 0, xr + sl, ts)
        return W

    @def_("f", 0.4)
    def _(D):
        W = 330 * cu; xs = sl + 20
        rx, ry = 150, 100
        montant(D, xs, 0, ASC - ry); pied(D, xs)
        D.trait(arc(xs + rx, ASC - t / 2 - ry, rx, ry, 180, 60))
        D.rect(xs - sl * 1.2, XH - t, xs + sl * 1.3, XH)
        D.chasse = (xs - sl * 1.2, xs + sl * 1.3)      # le crochet du haut déborde sur la lettre suivante
        return W

    @def_("t", 0.6)
    def _(D):
        W = 330 * cu; xs = sl + 10
        montant(D, xs, 0.3 * XH, XH * 1.28); D.rect(xs - w / 2, XH * 1.28 - ts, xs + w / 2, XH * 1.28)
        D.trait([(xs, 0.3 * XH)] + arc(xs + 70, 0.3 * XH, 70, 0.3 * XH - t / 2 + ov, 180, 280)[1:])
        D.rect(xs - sl * 1.2, XH - t, xs + sl * 1.4, XH)
        return W

    @def_("k", 0.6)
    def _(D):
        W = 480 * cu; xs = sl
        montant(D, xs, 0, ASC); pied(D, xs); drapeau(D, xs, ASC)
        ym = XH * 0.36
        D.ligne((xs, ym), (W - sl, XH), dt, 0, XH, ext0=False)
        D.ligne((W * 0.36, ym + (XH - ym) * 0.50), (W - sl, 0), dw * 0.9, 0, XH, ext0=False)
        tete(D, W - sl, XH, l=sl * 0.8, r=sl * 0.6); pied(D, W - sl, l=sl * 0.8, r=sl * 0.8)
        return W

    @def_("v", 0.3)
    def _(D):
        W = 500 * cu; xa = W / 2
        D.ligne((sl, XH), (xa - 4, 0), dw * 0.9, 0, XH)
        D.ligne((xa + 4, 0), (W - sl, XH), dt, 0, XH)
        tete(D, sl, XH); tete(D, W - sl, XH)
        return W

    @def_("w", 0.3)
    def _(D):
        W = 720 * cu; q = W / 4
        D.ligne((sl, XH), (q, 0), dw * 0.9, 0, XH)
        D.ligne((q + 6, 0), (2 * q, XH), dt, 0, XH)
        D.ligne((2 * q, XH), (3 * q - 6, 0), dw * 0.9, 0, XH)
        D.ligne((3 * q, 0), (W - sl, XH), dt, 0, XH)
        tete(D, sl, XH); tete(D, W - sl, XH); tete(D, 2 * q, XH, l=sl * 0.5, r=sl * 0.5)
        return W

    @def_("x", 0.5)
    def _(D):
        W = 500 * cu
        D.ligne((sl, XH), (W - sl, 0), dw * 0.9, 0, XH)
        D.ligne((W - sl, XH), (sl, 0), dt, 0, XH)
        for x in (sl, W - sl):
            tete(D, x, XH); pied(D, x)
        return W

    @def_("y", 0.3)
    def _(D):
        W = 500 * cu
        haut, bas = (W - sl, XH), (W * 0.24, -DS)                     # le délié descend jusqu'à la queue
        x_base = haut[0] + (bas[0] - haut[0]) * XH / (XH + DS)       # où il croise la ligne de base
        D.ligne((sl, XH), (x_base, 0), dw * 0.9, 0, XH)              # le plein le rejoint exactement là
        D.ligne(haut, bas, dt * 1.3, -DS, XH)
        D.rect(bas[0] - sl * 0.9, -DS, bas[0] + sl * 0.3, -DS + ts)    # petit pied au bout de la queue
        tete(D, sl, XH); tete(D, W - sl, XH)
        return W

    @def_("z", 0.6)
    def _(D):
        W = 440 * cu
        D.rect(0, XH - t, W, XH); bec_bas(D, 0, XH)
        D.rect(0, 0, W, t); bec_haut(D, W - tb, 0)
        D.ligne((W * 0.84, XH), (W * 0.14, 0), dw * 0.8, 0, XH)
        return W

    @def_("s")
    def _(D):
        W = 400 * cu
        spine(D, 0, -ov, W, XH + ov, ratio=0.255)
        return W

    # ---- CHIFFRES --------------------------------------------------------------------------------------------
    @def_("zero")
    def _(D):
        W = 520 * cu
        D.anneau(0, -ov, W, H + ov)
        return W

    @def_("one", 0.6)
    def _(D):
        W = 380 * cu; xs = W * 0.62
        montant(D, xs, 0, H); pied(D, xs, l=sl * 1.1, r=sl * 1.1)
        D.ligne((xs - 4, H), (xs - W * 0.42, H * 0.82), dt * 1.2, None, H, ext0=False)
        return W

    @def_("two")
    def _(D):
        W = 500 * cu
        rx, ry = (W - w) / 2, H * 0.26
        cy = H - t / 2 - ry
        D.trait(arc(W / 2, cy, rx, ry, 168, -38) + [(w / 2 + 14, t)])
        D.rect(0, 0, W, t)
        return W

    @def_("three")
    def _(D):
        W = 500 * cu; ym = H * 0.53
        ryT = (H - t / 2 - ym) / 2 + 2
        ryB = (ym - (-ov + t / 2)) / 2
        D.trait(arc(W / 2, H - t / 2 - ryT, (W - w) / 2 * 0.90, ryT, 150, -90))
        D.trait(arc(W / 2, -ov + t / 2 + ryB, (W - w) / 2, ryB, 90, -150))
        return W

    @def_("four", 0.6)
    def _(D):
        W = 540 * cu; xs = W * 0.70; yb = H * 0.30
        montant(D, xs, 0, H); pied(D, xs, l=sl * 1.1, r=sl * 1.1)
        D.ligne((xs, H), (0.03 * W + dw * 0.4, yb), dw * 0.75, None, H, ext0=True, ext1=False)
        D.rect(0, yb - t / 2, W, yb + t / 2)
        return W

    @def_("five")
    def _(D):
        W = 500 * cu; xl = w / 2 + 28; yt = H * 0.61
        D.rect(xl - w / 2, H - t, W * 0.92, H); bec_bas(D, W * 0.92 - tb, H)
        montant(D, xl, yt, H)
        ry = (yt - (-ov + t / 2)) / 2; cy = -ov + t / 2 + ry
        D.trait([(xl, yt - 6)] + arc(W / 2, cy, (W - w) / 2, ry, 128, -145))
        return W

    @def_("six")
    def _(D):
        W = 520 * cu
        D.anneau(0, -ov, W, H * 0.64)
        D.trait(arc(W / 2, H / 2, (W - w) / 2, (H + 2 * ov - t) / 2, 66, 214))
        return W

    @def_("nine")
    def _(D):
        W = 520 * cu
        D.anneau(0, -ov, W, H * 0.64)
        D.trait(arc(W / 2, H / 2, (W - w) / 2, (H + 2 * ov - t) / 2, 66, 214))
        D.tourne180(W, H)
        return W

    @def_("seven", 0.7)
    def _(D):
        W = 500 * cu
        D.rect(0, H - t, W, H); bec_bas(D, 0, H)
        D.ligne((W * 0.92, H), (W * 0.28, 0), dw, 0, H)
        return W

    @def_("eight")
    def _(D):
        W = 500 * cu
        D.anneau(W * 0.07, H * 0.49, W * 0.93, H + ov)
        D.anneau(0, -ov, W, H * 0.55)
        return W

    # ---- PONCTUATION -----------------------------------------------------------------------------------------
    r_pt = w * 0.60

    def point(D, x, y):
        D.trait([(x, y)], a=r_pt, b=r_pt)

    @def_("period")
    def _(D):
        point(D, r_pt, r_pt); return 2 * r_pt

    @def_("comma")
    def _(D):
        point(D, r_pt, r_pt)
        D.poly([(r_pt + r_pt * 0.8, r_pt), (r_pt - r_pt * 0.2, 0), (r_pt - r_pt * 1.0, -r_pt * 2.4), (r_pt + r_pt * 0.3, -r_pt * 0.8)])
        return 2 * r_pt

    @def_("colon")
    def _(D):
        point(D, r_pt, r_pt); point(D, r_pt, XH - r_pt); return 2 * r_pt

    @def_("semicolon")
    def _(D):
        point(D, r_pt, XH - r_pt)
        point(D, r_pt, r_pt)
        D.poly([(r_pt + r_pt * 0.8, r_pt), (r_pt - r_pt * 0.2, 0), (r_pt - r_pt * 1.0, -r_pt * 2.4), (r_pt + r_pt * 0.3, -r_pt * 0.8)])
        return 2 * r_pt

    @def_("periodcentered")
    def _(D):
        point(D, r_pt, XH * 0.52); return 2 * r_pt

    @def_("ampersand")
    def _(D):
        """Esperluette en un seul trait : pied droit → diagonale → boucle du haut → panse du bas → bras."""
        W = 640 * cu
        boucle = arc(W * 0.40, H * 0.775, W * 0.15, H * 0.19 - t / 2, 222, -48)
        panse = arc(W * 0.40, H * 0.29, W * 0.31, H * 0.29 - t / 2 + ov / 2, 128, 352)
        D.trait([(W * 0.93, t / 2 + 4), (W * 0.83, t / 2 + 4)] + boucle + panse + [(W - w / 2 - 6, H * 0.46)])
        D.rect(W - w / 2 - 6 - sl * 0.7, H * 0.46 - ts / 2, W - w / 2 - 6 + sl * 0.7, H * 0.46 + ts / 2)
        return W

    @def_("exclam")
    def _(D):
        xc = r_pt
        D.poly([(xc - w * 0.52, H), (xc + w * 0.52, H), (xc + t * 0.55, H * 0.26), (xc - t * 0.55, H * 0.26)])
        point(D, xc, r_pt); return 2 * r_pt

    @def_("question")
    def _(D):
        W = 440 * cu; ry = H * 0.25; cy = H - t / 2 - ry
        rx = (W - w) / 2
        D.trait(arc(W / 2, cy, rx, ry, 170, -80) + [(W / 2 - 4, H * 0.30)])
        point(D, W / 2 - 4, r_pt); return W

    def coin(D, x):
        D.poly([(x - w * 0.5, H), (x + w * 0.5, H), (x + t * 0.5, H * 0.70), (x - t * 0.5, H * 0.70)])

    @def_("quotesingle")
    def _(D):
        coin(D, w * 0.5); return w

    @def_("quotedbl")
    def _(D):
        coin(D, w * 0.5); coin(D, w * 0.5 + w * 1.5); return w * 2.0

    @def_("quoteright")
    def _(D):
        point(D, r_pt, H - r_pt)
        D.poly([(r_pt + r_pt * 0.8, H - r_pt), (r_pt - r_pt * 0.2, H), (r_pt - r_pt * 1.0, H - r_pt * 3.0), (r_pt + r_pt * 0.3, H - r_pt * 1.6)])
        return 2 * r_pt

    @def_("hyphen")
    def _(D):
        W = 280 * cu; D.rect(0, H * 0.36, W, H * 0.36 + t * 1.5); return W

    @def_("endash")
    def _(D):
        W = 500 * cu; D.rect(0, H * 0.36, W, H * 0.36 + t * 1.3); return W

    @def_("emdash")
    def _(D):
        W = 860 * cu; D.rect(0, H * 0.36, W, H * 0.36 + t * 1.3); return W

    @def_("parenleft")
    def _(D):
        R = 240
        D.trait(arc(R, H * 0.40, R, H * 0.62, 128, 232), a=w * 0.46, b=t * 0.5)
        return R * 0.62

    @def_("parenright")
    def _(D):
        R = 240
        D.trait(arc(-R * 0.38 + 0, H * 0.40, R, H * 0.62, 52, -52), a=w * 0.46, b=t * 0.5)
        D.polys = [[(x + R * 0.38 + 0, y) for x, y in p] for p in D.polys]
        return R * 0.62

    @def_("slash", 0.2)
    def _(D):
        W = 400 * cu; D.ligne((0, -60), (W, H + 40), dt * 1.5, -60, H + 40); return W

    def chevron(D, x0, x1, ymid, sens):
        h = H * 0.17
        pts = [(x1, ymid + h), (x0, ymid), (x1, ymid - h)] if sens < 0 else [(x0, ymid + h), (x1, ymid), (x0, ymid - h)]
        D.trait(pts, a=t * 0.85 + 6, b=t * 0.85 + 6)

    @def_("guillemotleft")
    def _(D):
        yc = XH * 0.56
        chevron(D, 20, 140, yc, -1); chevron(D, 170, 290, yc, -1); return 310

    @def_("guillemotright")
    def _(D):
        yc = XH * 0.56
        chevron(D, 20, 140, yc, 1); chevron(D, 170, 290, yc, 1); return 310

    @def_("dollar")
    def _(D):
        W = 480 * cu
        spine(D, 0, H * 0.04, W, H * 0.96, ratio=0.25)
        D.rect(W / 2 - t * 0.55, -70, W / 2 + t * 0.55, H + 70)
        return W

    @def_("Euro")
    def _(D):
        W = 600 * cu
        rx, ry = (W * 0.84 - w) / 2, (H + 2 * ov - t) / 2
        D.trait(arc(W * 0.42, H / 2, rx, ry, 42, 318))
        for y in (H * 0.43, H * 0.58):
            D.rect(0, y - t / 2, W * 0.62, y + t / 2)
        return W

    @def_("space")
    def _(D):
        return P["space"]

    # ---- ACCENTS (centrés sur x = 0, déplacés au montage) -----------------------------------------------------
    y0, y1 = XH + (ASC - XH) * 0.40, XH + (ASC - XH) * 0.40 + 150
    ea = max(dt * 1.6, 30)

    def effile(D, bas, haut, e0, e1):
        dx, dy = haut[0] - bas[0], haut[1] - bas[1]; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
        D.poly([(bas[0] + nx * e0 / 2, bas[1] + ny * e0 / 2), (haut[0] + nx * e1 / 2, haut[1] + ny * e1 / 2),
                (haut[0] - nx * e1 / 2, haut[1] - ny * e1 / 2), (bas[0] - nx * e0 / 2, bas[1] - ny * e0 / 2)])

    @def_("acute")
    def _(D):
        effile(D, (-45, y0), (55, y1), max(t * 0.7, 14), max(w * 0.55, ea)); return 0

    @def_("grave")
    def _(D):
        effile(D, (45, y0), (-55, y1), max(t * 0.7, 14), max(w * 0.55, ea)); return 0

    @def_("circumflex")
    def _(D):
        D.ligne((-90, y0), (0, y1), ea, y0, y1); D.ligne((0, y1), (90, y0), ea * 1.15, y0, y1); return 0

    @def_("dieresis")
    def _(D):
        yy = (y0 + y1) / 2 + 10
        rp = max(w * 0.40, 26)
        D.trait([(-70, yy)], a=rp, b=rp); D.trait([(70, yy)], a=rp, b=rp); return 0

    @def_("cedilla")
    def _(D):
        D.trait([(-10, ts), (8, -50)] + arc(-4, -84, 40, 34, 90, -150), a=max(t * 0.75, 15), b=max(t * 0.75, 15), n=12)
        return 0

    return G
