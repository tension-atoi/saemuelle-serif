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
from moteur import Dessin, arc, pol, coupe_y, horaire, enveloppe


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

    def trait_coupe(D, pts, ymin=None, ymax=None):
        """Trait de plume coupé net entre deux horizontales (chaque morceau du balayage est convexe)."""
        T = Dessin(D.P); T.trait(pts)
        for q in T.polys:
            q = coupe_y(q, ymin, ymax)
            if len(q) >= 3:
                D.poly(q)

    def inter(p, d, q, e):
        """Intersection des droites (p, direction d) et (q, direction e)."""
        den = d[0] * e[1] - d[1] * e[0]
        k = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
        return (p[0] + d[0] * k, p[1] + d[1] * k)

    def plume_en(x, y):
        a, b, t_ = P["na"], P["nb"], math.radians(P["ang"])
        return [(x + a * math.cos(u) * math.cos(t_) - b * math.sin(u) * math.sin(t_),
                 y + a * math.cos(u) * math.sin(t_) + b * math.sin(u) * math.cos(t_))
                for u in (2 * math.pi * k / 72 for k in range(72))]

    def goutte(D, x, y, r, bout=None):
        """Terminaison en goutte : un ovale un peu plus haut que large.
        bout = extrémité du trait de plume qui y mène : on ajoute l'enveloppe de la goutte et de la plume posée
        à ce bout. Le trait s'élargit alors en douceur jusqu'à la goutte (vraie forme de goutte), et le bout
        de la plume, long et mince, ne dépasse plus en petite pointe."""
        D.trait([(x, y)], a=r * 0.92, b=r * 1.08)
        if bout is not None:
            bouts = [bout] if isinstance(bout[0], (int, float)) else bout
            plume = [q for b_ in bouts for q in plume_en(*b_)]
            ovale = [(x + r * 0.92 * math.cos(u), y + r * 1.08 * math.sin(u)) for u in (2 * math.pi * k / 72 for k in range(72))]
            D.poly(enveloppe(plume + ovale))

    def le_long(cx, cy, rx, ry, a, sens, pas=5, n=3):
        """Bouts de plume le long d'un arc, depuis son extrémité a vers l'intérieur du trait (sens = ±1) :
        la goutte s'enveloppe avec eux et se fond dans la courbe, sans creux entre la bille et le trait."""
        return [pol(cx, cy, rx, ry, a + sens * pas * k) for k in range(n)]

    def goutte_arc(D, cx, cy, rx, ry, a, sens, r, k=0.45, span=14):
        """Goutte au bout d'un arc : la bille glisse du bout vers le centre de l'arc (côté intérieur de la courbe),
        de sorte que son bord extérieur prolonge celui du trait ; plus de bec qui dépasse au-dessus de la bille."""
        x, y = pol(cx, cy, rx, ry, a)
        dx, dy = cx - x, cy - y; L = math.hypot(dx, dy)
        bx, by = x + dx / L * r * k, y + dy / L * r * k
        D.trait([(bx, by)], a=r * 0.92, b=r * 1.08)
        # le trait (arrêté 14° avant) s'amincit vers la bille : plumes de plus en plus petites, enveloppées avec elle
        ovale = [(bx + r * 0.92 * math.cos(u), by + r * 1.08 * math.sin(u)) for u in (2 * math.pi * j / 72 for j in range(72))]
        for i in range(6):
            q = pol(cx, cy, rx, ry, a + sens * span * (i + 1) / 6)
            f_ = (0.35 if span <= 14 else 0.2) + (0.65 if span <= 14 else 0.8) * (i + 1) / 6
            plume = [(q[0] + (u - q[0]) * f_, q[1] + (v - q[1]) * f_) for u, v in plume_en(*q)]
            D.poly(enveloppe(plume + ovale))

    def _effile(D, pts, r, m, dx, dy, a, b):
        """Goutte au bout de pts (dernier point) : bille + plumes de plus en plus petites sur les m derniers points."""
        bx, by = pts[-1][0] + dx, pts[-1][1] + dy
        ovale = [(bx + r * 0.92 * math.cos(u), by + r * 1.08 * math.sin(u)) for u in (2 * math.pi * j / 72 for j in range(72))]
        D.trait([(bx, by)], a=r * 0.92, b=r * 1.08)
        for i in range(1, m):
            q0 = pts[len(pts) - m + i]
            T = Dessin(D.P); T.trait([q0], a=a, b=b)
            f_ = 1.0 - 0.65 * i / m
            plume = [(q0[0] + (u - q0[0]) * f_, q0[1] + (v - q0[1]) * f_) for poly in T.polys for u, v in poly]
            D.poly(enveloppe(plume + ovale))

    def trait_goutte(D, pts, r, m=6, dx=0.0, dy=0.0, a=None, b=None, debut=None, m0=5, dx0=0.0, dy0=0.0):
        """Trait libre (liste de points) fini en goutte : le trait plein s'arrête m points avant la fin, puis
        des plumes de plus en plus petites, enveloppées avec la bille, l'amincissent jusqu'à elle.
        debut = rayon d'une seconde goutte, au premier point (même construction, à rebours)."""
        D.trait(pts[(m0 - 1 if debut else 0):len(pts) - m + 1], a=a, b=b)
        _effile(D, pts, r, m, dx, dy, a, b)
        if debut:
            _effile(D, pts[::-1], debut, m0, dx0, dy0, a, b)

    def panse(D, xs, ytop, ybot, xr):
        """Panse de B, D, P, R : départ du fût, demi-ellipse, retour au fût. xr = bord extérieur droit."""
        yt, yb = ytop - ey, ybot + ey
        ry, cy = (yt - yb) / 2, (yt + yb) / 2
        xa = xs + (xr - xs) * 0.32
        rx = (xr - ex) - xa
        D.trait([(xs, yt), (xa, yt)] + arc(xa, cy, rx, ry, 90, -90) + [(xs, yb)])

    def spline_c2(Q, n):
        """Spline cubique naturelle passant par les points Q (paramètre = longueur des cordes)."""
        m = len(Q); t = [0.0]
        for i in range(1, m):
            t.append(t[-1] + math.hypot(Q[i][0] - Q[i - 1][0], Q[i][1] - Q[i - 1][1]))
        h = [t[i + 1] - t[i] for i in range(m - 1)]
        def derivees2(v):                                   # système tridiagonal, extrémités naturelles
            A = [0.0] * m; B = [1.0] * m; C = [0.0] * m; R = [0.0] * m
            for i in range(1, m - 1):
                A[i], B[i], C[i] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
                R[i] = 6 * ((v[i + 1] - v[i]) / h[i] - (v[i] - v[i - 1]) / h[i - 1])
            for i in range(1, m):
                k = A[i] / B[i - 1]; B[i] -= k * C[i - 1]; R[i] -= k * R[i - 1]
            M = [0.0] * m; M[-1] = R[-1] / B[-1]
            for i in range(m - 2, -1, -1):
                M[i] = (R[i] - C[i] * M[i + 1]) / B[i]
            return M
        Mx, My = derivees2([q[0] for q in Q]), derivees2([q[1] for q in Q])
        def val(v, M, i, u):
            a, b = 1 - u, u; hh = h[i]
            return a * v[i] + b * v[i + 1] + ((a**3 - a) * M[i] + (b**3 - b) * M[i + 1]) * hh * hh / 6
        X, Y = [q[0] for q in Q], [q[1] for q in Q]
        sortie = [Q[0]]
        for i in range(m - 1):
            for k in range(1, n + 1):
                u = k / n
                sortie.append((val(X, Mx, i, u), val(Y, My, i, u)))
        return sortie

    def spine(D, x0, y0, x1, y1, ratio=0.25, a0=40):
        """Ligne médiane d'un S, d'un seul tenant : une spline cubique (courbure continue) par sept points :
        bout du haut, sommet, épaule gauche, CENTRE, épaule droite, base, bout du bas. Symétrie de rotation.
        (Avant : deux arcs d'ellipse reliés par une droite, d'où deux angles de part et d'autre de l'épine.)"""
        g, d, b_, h_ = x0 + ex, x1 - ex, y0 + ey, y1 - ey
        L, Hh = d - g, h_ - b_
        P = lambda u, v: (g + u * L, b_ + v * Hh)
        ve = 1 - ratio                                     # hauteur de l'épaule du haut (centre de l'ovale du haut)
        ca, sa = math.cos(math.radians(a0)), math.sin(math.radians(a0))
        p0 = P(0.5 + 0.5 * ca, ve + ratio * sa)
        t0 = (-sa * 0.5 * L, ca * ratio * Hh)              # tangente de l'ovale du haut en a0
        cles = [p0, P(0.52, 1.0), P(0.0, ve), P(0.5, 0.5), P(1.0, 1 - ve), P(0.48, 0.0), P(0.5 - 0.5 * ca, 1 - ve - ratio * sa)]
        pts = spline_c2(cles, 24)
        D.trait(pts)
        return pts[0], pts[-1]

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
        dW = dw * 0.84                                       # quatre traits : pleins un peu allégés (sinon la lettre penche)
        D.ligne((sl, H), (q + 4 - dW * 0.3, -12), dW, -12, H)
        D.ligne((q + 4, -12), (2 * q, H * 0.92), dt, -12, H)
        D.ligne((2 * q - 10, H), (3 * q - 4 - dW * 0.3, -12), dW, -12, H)
        D.ligne((3 * q - 4, -12), (W - sl, H), dt, -12, H)
        tete(D, sl, H, ep=dW * 1.1, conges=False); tete(D, W - sl, H, ep=dt * 1.4, conges=False); tete(D, 2 * q - 10, H, l=sl * 0.8, r=sl * 0.8, ep=dW, conges=False)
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
        P0, P1, P2 = (W * 0.40, ey + 14), (W * 0.64, -60), (W * 0.90, -96)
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
        xb = x + ex * 0.55                                                         # bec : bord vertical qui s'évase
        D.poly(enveloppe(plume_en(x, y) + [(xb, y + ey * 0.6), (xb, y - bk * 0.95), (xb - t, y - bk * 0.95)]))
        x, y = pol(W / 2, H / 2, rx, ry, 318)                                      # bas : petit bec qui se relève,
        xb = x + ex * 0.45                                                         # coupé net (plus de pointe effilée)
        D.poly(enveloppe(plume_en(x, y) + [(xb, y - ey * 0.6), (xb, y + bk * 0.5), (xb - t * 0.7, y + bk * 0.5)]))
        return W

    @def_("G")
    def _(D):
        W = 680 * cu
        cx, cy = W / 2, H / 2
        rx, ry = W / 2 - ex, (H + 2 * ov) / 2 - ey
        ys = H * 0.46; fin = 334
        # le C ouvert : l'arc remonte à droite ; le fût droit naît là où il finit, son bord droit
        # affleure le bout de l'arc (ce qui reste en dessous forme l'éperon, comme au G de Garamond)
        D.trait(arc(cx, cy, rx, ry, 48, fin))
        xe, ye = pol(cx, cy, rx, ry, fin)
        xR = max(q[0] for q in plume_en(xe, ye)); ef = w * 0.92
        xr = xR - ef / 2
        montant(D, xr, ye - ey * 0.5, ys, ef)
        x, y = pol(cx, cy, rx, ry, 48)
        xb = x + ex * 0.55                                                          # bec du haut, comme le C
        D.poly(enveloppe(plume_en(x, y) + [(xb, y + ey * 0.6), (xb, y - bk * 0.95), (xb - t, y - bk * 0.95)]))
        g_ = ef / 2
        D.rect(xr - g_ - se * 1.2, ys - ts, xr + g_, ys)                             # barre : empattement tourné vers la gauche
        conge(D, xr - g_, ys - ts, -1, -1, min(BL, se * 1.2))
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

    def becs_s(D, haut, bas, b_):
        """Becs du S, comme celui du C : un bord vertical qui pend au bout du haut, et son symétrique qui
        se relève au bout du bas (au lieu d'un bout de plume coupé en biais)."""
        x, y = haut; xb = x + ex * 0.55
        D.poly(enveloppe(plume_en(x, y) + [(xb, y + ey * 0.6), (xb, y - b_), (xb - t * 0.55, y - b_)]))
        x, y = bas; xb = x - ex * 0.55
        D.poly(enveloppe(plume_en(x, y) + [(xb, y - ey * 0.6), (xb, y + b_), (xb + t * 0.55, y + b_)]))

    @def_("S")
    def _(D):
        W = 500 * cu
        haut, bas = spine(D, 0, -ov, W, H + ov, ratio=0.245, a0=30)
        becs_s(D, haut, bas, bk * 0.6)
        return W

    @def_("J", 0.6)
    def _(D):
        W = 380 * cu; xj = W - sl
        rxh, ryh = W * 0.36, 120
        cy = -110 + ey + ryh
        montant(D, xj, cy + 30, H); tete(D, xj, H)
        cj = xj - rxh + (w / 2 - ex)                                     # le bord extérieur de la courbe prolonge exactement le fût
        D.trait([(cj + rxh, cy + 50)] + arc(cj, cy, rxh, ryh, 0, -150))   # la courbe part verticale, dans le fût
        x, y = pol(cj, cy, rxh, ryh, -150)
        goutte(D, x + w * 0.05, y + w * 0.05, w * 0.34,
               bout=[pol(cj, cy, rxh, ryh, a) for a in (-150, -140, -130, -120)])      # goutte fondue dans la courbe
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
        D.rect(xl - w / 2, cy, xl + w / 2, cy + 60)                        # raccord net avec le fût gauche
        D.rect(xr - ep_d / 2, 0, xr + ep_d / 2 + se * 1.1, ts)             # pied du fût droit, vers la droite
        conge(D, xr + ep_d / 2, ts, 1, 1, min(BL, se * 1.1))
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
        tige(D, xj, cy + 30, XH)
        cj = xj - rxh + (w / 2 - ex)
        D.trait([(cj + rxh, cy + 50)] + arc(cj, cy, rxh, ryh, 0, -160))
        x, y = pol(cj, cy, rxh, ryh, -160)
        goutte(D, x + w * 0.05, y + w * 0.05, w * 0.38,
               bout=[pol(cj, cy, rxh, ryh, a) for a in (-160, -150, -140, -130)])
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
        D.trait(arc(W / 2, XH / 2, rx, ry, 56, 318))
        goutte_arc(D, W / 2, XH / 2, rx, ry, 42, 1, w * 0.44, k=0.15)
        return W

    def dessin_e(D, W):
        rx, ry = W / 2 - ex, (XH + 2 * ov) / 2 - ey
        yb = XH * 0.57                                   # œil petit et haut : signature Garamond
        D.trait(arc(W / 2, XH / 2, rx, ry, 30, 322))
        # départ du bol : coupé net au ras du dessous de la barre (avant, le bout de la plume pendait sous la barre)
        trait_coupe(D, arc(W / 2, XH / 2, rx, ry, -8, 34), ymin=yb - t * 0.42)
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
        yq = XH * 0.22                                    # bas du fût : la queue part d'ici
        montant(D, xs, yq if pied_droit else 0, XH * 0.70)
        rxa, rya = (xs - w * 0.55) / 2 + 6, XH * 0.30
        cya = XH + ov - ey - rya
        # crochet : finit à 0° (trait vertical, épaisseur du fût) puis descend droit dans le fût : aucune bosse
        D.trait(arc(xs - rxa, cya, rxa, rya, 136, 0) + [(xs, cya - 40)])
        goutte_arc(D, xs - rxa, cya, rxa, rya, 150, -1, w * 0.45, k=0.15)
        if pied_droit:                                    # queue : le fût s'arrondit vers la droite sur la ligne de base
            rq = se * 1.3
            D.trait([(xs, yq + 40)] + arc(xs + rq, yq, rq, yq - ey + ov * 0.5, 180, 292)[1:])
        return xs

    @def_("a")
    def _(D):
        W = 430 * cu
        dessin_a(D, W)
        return W

    @def_("b")
    def _(D):
        W = 480 * cu; xs = sl
        tige(D, xs, -ov, ASC)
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
        yo = XH + ov - ey
        xo = W - w * 0.28
        oreille = [(x1 - w * 0.6 + (xo - x1 + w * 0.6) * k / 12, yo - 4 + 10 * (k / 12) ** 2) for k in range(13)]
        trait_goutte(D, oreille, w * 0.26, m=5, dy=w * 0.08)                 # oreille : un drapeau délié, fini en goutte
        cxl, ryl = W * 0.30, XH * 0.19
        yt_b = yb0 - ryl * 1.05 + ey
        D.anneau(-W * 0.02, -DS - ov, W * 0.98, yt_b)                        # grande boucle du bas
        cxb, cyb = W * 0.48, (-DS - ov + yt_b) / 2
        rxb, ryb = W * 0.50 - ex, (yt_b + DS + ov) / 2 - ey
        cxh, cyh = (W * 0.06 + x1) / 2, (yb0 + XH + ov) / 2
        rxh, ryh = (x1 - W * 0.06) / 2 - ex, (XH + ov - yb0) / 2 - ey
        # lien : part de l'axe de la panse du haut (en bas à gauche, tangent), descend, et se couche sur l'axe
        # de la grande boucle (tangent aussi) : les deux boucles sont enfin reliées, sans vague
        D.trait(spline_c2([pol(cxh, cyh, rxh, ryh, 238), pol(cxh, cyh, rxh, ryh, 252),
                           (W * 0.24, (yb0 + yt_b) / 2 - ey * 0.2),
                           pol(cxb, cyb, rxb, ryb, 122), pol(cxb, cyb, rxb, ryb, 100)], 12))
        return W

    def arche(D, xs, xr):
        rx = (xr - xs) / 2; ry = XH * 0.32
        cy = XH + ov * 0.3 - ey - ry
        # l'arche part de l'intérieur du fût (le bout de la plume y reste caché), finit à 0° et descend droit
        # dans le fût de droite : à 0° le trait est vertical, il a exactement l'épaisseur du fût, donc aucune marche
        D.trait([(xs, cy + ry * 0.15)] + arc(xs + rx, cy, rx, ry, 158, 0) + [(xr, cy - ry * 0.6)])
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
        D.trait(arc(xs + rx, cy, rx, ry, 158, 86))
        goutte_arc(D, xs + rx, cy, rx, ry, 72, 1, w * 0.42, k=0.15)
        return W

    @def_("u")
    def _(D):
        W = 500 * cu; xl, xr = sl, W - sl
        ry = XH * 0.32; cy = -ov + ey + ry
        tige(D, xl, cy, XH)
        # comme l'arche du n, retournée : départ vertical dans le fût de gauche, arrivée cachée dans celui de droite
        D.trait([(xl, cy + 30)] + arc((xl + xr) / 2, cy, (xr - xl) / 2, ry, 180, 360) + [(xr, cy + 40)])
        tige(D, xr, 0, XH); pied(D, xr, l=w / 2)
        return W

    @def_("f", 0.4)
    def _(D):
        W = 320 * cu; xs = sl + 10
        rx, ry = 120, 95
        montant(D, xs, 0, ASC - ry); pied(D, xs, r=sl * 1.15)
        D.trait(arc(xs + rx, ASC - ey - ry, rx, ry, 192, 54))
        goutte_arc(D, xs + rx, ASC - ey - ry, rx, ry, 40, 1, w * 0.40, k=0.15)
        D.rect(xs - sl * 1.05, XH - t, xs + sl * 1.25, XH)
        D.chasse = (xs - sl, xs + sl * 1.25)
        return W

    @def_("t", 0.6)
    def _(D):
        W = 320 * cu; xs = sl + 10
        yh = XH * 1.20
        montant(D, xs, XH * 0.28, yh)
        D.poly([(xs - w / 2, yh), (xs + w / 2, yh), (xs + w / 2, yh + w * 0.75)])           # pointe en biseau
        D.trait([(xs, XH * 0.28 + 40)] + arc(xs + 80, XH * 0.28, 80, XH * 0.28 - ey + ov, 180, 295)[1:])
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
        D.ligne(haut, bas, dt * 1.2, None, XH, ext1=False)
        # bras épais : coupé le long du bord gauche du bras fin, la pointe du V tombe sur ce bord (pas de bloc)
        u = (bas[0] - haut[0], bas[1] - haut[1]); L = math.hypot(*u); u = (u[0] / L, u[1] / L)
        nf = (-u[1] * dt * 0.6, u[0] * dt * 0.6)
        bords = [(haut[0] + nf[0], haut[1] + nf[1]), (haut[0] - nf[0], haut[1] - nf[1])]
        bord = min(bords, key=lambda q: q[0] - q[1] * u[0] / u[1])          # le bord le plus à gauche
        A, B = (sl, XH), (x_base, 0)
        v = (B[0] - A[0], B[1] - A[1]); L = math.hypot(*v); v = (v[0] / L, v[1] / L)
        m = (-v[1] * dw * 0.45, v[0] * dw * 0.45)
        g0, d0 = (A[0] - m[0] - v[0] * 80, A[1] - m[1] - v[1] * 80), (A[0] + m[0] - v[0] * 80, A[1] + m[1] - v[1] * 80)
        D.poly(coupe_y([g0, d0, inter(d0, v, bord, u), inter(g0, v, bord, u)], None, XH))
        fin = (bas[0] - 52, -DS + 34)
        queue = spline_c2([(bas[0] + 6, bas[1] + 10), (bas[0] - 14, -DS + 26), (bas[0] - 36, -DS + 14), fin], 10)
        trait_goutte(D, queue, w * 0.36, m=8, dy=w * 0.12, a=dt * 0.6, b=dt * 0.6)   # goutte fondue dans la queue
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
        haut, bas = spine(D, 0, -ov, W, XH + ov, ratio=0.25, a0=30)
        becs_s(D, haut, bas, bk * 0.4)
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
        """Æ : la jambe fine du A monte jusqu'au fût du E, qui remplace la jambe épaisse.
        La diagonale est coupée net à la hauteur des capitales et la barre du haut part exactement de son bord
        gauche : plus de corniche qui dépasse."""
        We = 540 * cu
        xg = sl - 6
        xE = xg + 0.36 * H * cu
        xd = xE - w * 0.3                                                    # axe de la diagonale en haut
        D.ligne((xg, 0), (xd, H), dt, 0, H)
        ang = math.atan2(H, xd - xg)
        gauche_haut = xd - dt / 2 / math.sin(ang)                            # bord gauche de la diagonale à y = H
        pied(D, xg, ep=dt * 1.4, conges=False)
        yb = H * 0.30
        D.rect(xg + (xd - xg) * yb / H, yb - t * 0.42, xE, yb + t * 0.42)
        montant(D, xE, 0, H); pied(D, xE, r=w / 2)
        fin = xE + We - sl
        D.rect(gauche_haut, H - t, fin * 0.97, H); bec_bas(D, fin * 0.97, H)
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
        D.trait(arc(W / 2, cy, rx, ry, 151, -36) + [(ex + 10, t)])
        D.rect(0, 0, W, t); bec_haut(D, W)
        goutte_arc(D, W / 2, cy, rx, ry, 165, -1, w * 0.42, k=0.15)
        return W

    @def_("three")
    def _(D):
        W = 480 * cu; ym = H * 0.54
        ryT = (H - ey - ym) / 2 + 2
        ryB = (ym - (-ov + ey)) / 2
        cT = (W / 2 - 10, H - ey - ryT, (W / 2 - ex) * 0.88, ryT)
        haut = arc(*cT, 138, -80)
        # langue du milieu : l'arc du haut se prolonge (tangent) vers la gauche et s'amincit en une petite goutte
        langue = spline_c2([pol(*cT, -64), pol(*cT, -80), pol(*cT, -94), (W * 0.36, ym + 2), (W * 0.28, ym + 8)], 8)[17:]
        trait_goutte(D, haut + langue, w * 0.16, m=6, dy=w * 0.02)
        # panse du bas : part sous la langue, coupée net à sa hauteur (rien ne dépasse)
        trait_coupe(D, arc(W / 2, -ov + ey + ryB, W / 2 - ex, ryB, 92, -138), ymax=ym)
        goutte_arc(D, W / 2 - 10, H - ey - ryT, (W / 2 - ex) * 0.88, ryT, 152, -1, w * 0.40, k=0.15)
        goutte_arc(D, W / 2, -ov + ey + ryB, W / 2 - ex, ryB, -152, 1, w * 0.40, k=0.15)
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
        xh = xs + W * 0.07                                       # le fût penche : son haut part vers la droite
        D.rect(xh - ex - 6, H - t, W * 0.92, H); bec_bas(D, W * 0.92, H)
        fut = spline_c2([(xh, H - ey), (xs + W * 0.025, (H + ys) / 2), (xs, ys + 40)], 10)   # légèrement galbé
        trait_coupe(D, fut + arc(W / 2, cy, rx, ry, 150, -136), ymax=H)   # fût et panse d'un seul trait
        goutte_arc(D, W / 2, cy, rx, ry, -150, 1, w * 0.40, k=0.15)
        return W

    def corps_six(D, W):
        """Panse fermée, et le trait du haut qui descend le long de la gauche et s'y fond (une spline,
        tangente à la panse à son point le plus à gauche) ; goutte au départ, en haut à droite."""
        y0, y1 = -ov, H * 0.62
        D.anneau(0, y0, W, y1)
        cxb, cyb = W / 2, (y0 + y1) / 2
        rxb, ryb = W / 2 - ex, (y1 - y0) / 2 - ey
        cxg, cyg, rxg, ryg = W / 2, H / 2, W / 2 - ex, (H + 2 * ov) / 2 - ey
        # grand arc du haut jusqu'à son point le plus à gauche (tangente verticale), descente droite,
        # puis la panse reprend au même point, verticale elle aussi : aucun angle
        D.trait(arc(cxg, cyg, rxg, ryg, 78, 180) + arc(cxb, cyb, rxb, ryb, 180, 205))
        goutte_arc(D, cxg, cyg, rxg, ryg, 62, 1, w * 0.34, k=0.15, span=16)

    @def_("six")
    def _(D):
        W = 500 * cu
        corps_six(D, W)
        return W

    @def_("nine")
    def _(D):
        W = 500 * cu
        corps_six(D, W)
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
        D.trait(arc(W / 2, cy, W / 2 - ex, ry, 151, -80) + [(W / 2 - 4, H * 0.30)])
        goutte_arc(D, W / 2, cy, W / 2 - ex, ry, 165, -1, w * 0.40, k=0.15)
        point(D, W / 2 - 4, r_pt); return W

    @def_("ampersand")
    def _(D):
        """Esperluette en un seul trait : attaque du pied → diagonale → boucle du haut → panse du bas → bras
        qui remonte vers la droite et finit en goutte (avant : une barre posée en l'air au bout du bras)."""
        W = 660 * cu
        boucle = arc(W * 0.40, H * 0.77, W * 0.15, H * 0.19 - ey, 222, -48)
        panse_ = arc(W * 0.40, H * 0.29, W * 0.31, H * 0.29 - ey + ov / 2, 128, 362)
        # bras : spline qui prolonge la panse (on y inclut ses derniers points : tangente continue, plus de vague)
        bras = spline_c2([panse_[-9], panse_[-5], panse_[-1], (W * 0.79, H * 0.43), (W * 0.88, H * 0.47)], 10)[21:]
        # pied : petite queue qui file à droite et se relève, finie en goutte (au lieu d'un bout de plume plat)
        pied_ = spline_c2([(W * 1.00, ey + 46), (W * 0.96, ey + 14), (W * 0.90, ey + 1), (W * 0.84, ey)], 6)
        tout = pied_ + boucle + panse_[:-1] + bras
        D.trait(tout[4:])
        _effile(D, tout[::-1], w * 0.20, 5, 0.0, w * 0.06, None, None)
        # bout du bras : un bec vertical, comme celui du C (au lieu d'une bille au bout d'une tige)
        x, y = bras[-1]; xb = x + ex * 0.55
        D.poly(enveloppe(plume_en(x, y) + [(xb, y + ey * 0.6), (xb, y - bk * 0.75), (xb - t * 0.7, y - bk * 0.75)]))
        return W

    def coin(D, x):
        """Guillemet droit : une larme qui tombe (tête ronde, pointe fine), au lieu d'un coin taillé à plat."""
        r = w * 0.50; yc = H - r
        tete_ = [(x + r * math.cos(u), yc + r * math.sin(u)) for u in (2 * math.pi * k / 48 for k in range(48))]
        D.poly(enveloppe(tete_ + [(x - t * 0.22, H * 0.68), (x + t * 0.22, H * 0.68)]))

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
        h = XH * 0.22
        # un seul polygone (pointant à gauche, puis retourné si besoin) : branche du haut déliée, du bas pleine,
        # bouts coupés à l'horizontale, pointe vive
        L = x1 - x0; lg = math.hypot(L, h)
        e_h, e_b = max(dt * 1.1, 18) * lg / h, max(w * 0.45, 26) * lg / h      # largeurs mesurées à l'horizontale
        T = (0.0, 0.0)
        d1, d2 = (L - e_h, h), (L - e_b, -h)
        I = inter((L, h), d1, (L, -h), d2)
        pts = [T, (L - e_h, h), (L, h), I, (L, -h), (L - e_b, -h)]
        if sens > 0:
            pts = [(L - x, y) for x, y in pts]
        D.poly(horaire([(x0 + x, ymid + y) for x, y in pts]))

    @def_("guillemotleft")
    def _(D):
        yc = XH * 0.50
        chevron(D, 20, 160, yc, -1); chevron(D, 160, 300, yc, -1); return 320

    @def_("guillemotright")
    def _(D):
        yc = XH * 0.50
        chevron(D, 20, 160, yc, 1); chevron(D, 160, 300, yc, 1); return 320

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
        """Cinq pétales en larme (fins au centre, ronds au bout), au lieu de trois bâtons croisés."""
        W = 400 * cu; cx, cy = W / 2, H - 175; R = 150; rb = max(w * 0.36, 24); rc = max(t * 0.45, 12)
        for k in range(5):
            u = math.radians(90 + 72 * k); ux, uy = math.cos(u), math.sin(u)
            bx, by = cx + ux * (R - rb), cy + uy * (R - rb)
            D.poly(enveloppe([(bx + rb * math.cos(v), by + rb * math.sin(v)) for v in (2 * math.pi * j / 36 for j in range(36))] +
                             [(cx + rc * math.cos(v), cy + rc * math.sin(v)) for v in (2 * math.pi * j / 12 for j in range(12))]))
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
        W = 440 * cu; h = 200; y0 = H - h; c0, c1 = max(t * 0.6, 16), max(w * 0.62, 34)
        # comme l'accent du ê : jambe gauche déliée, jambe droite pleine, pointe vive
        D.poly([(50, y0), (W / 2, H), (W - 50, y0), (W - 50 - c1 * 1.25, y0), (W / 2, H - c1 * 1.15), (50 + c0 * 1.3, y0)]); return W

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
        # tige et queue d'un seul trait de plume : descend, tourne, file à droite et rejoint le grand cercle
        xe, ye = pol(cx, cy, rx, ry, -30)
        cles = [(xt, cy + ri * 0.7), (xt, cy), (xt + 14, cy - ri * 0.8), ((xt + xe) / 2, ye - 6),
                (xe, ye), pol(cx, cy, rx, ry, -16)]
        trait_coupe(D, spline_c2(cles, 16), ymax=cy + ri + ey * 0.4)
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
        chevron(D, 20, 160, XH * 0.50, -1); return 180

    @def_("guilsinglright")
    def _(D):
        chevron(D, 20, 160, XH * 0.50, 1); return 180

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
        """ß : un ſ qui se replie en s. Le fût monte, passe par-dessus en un petit ventre qui revient à la taille ;
        un second trait repart de la taille pour le grand ventre du bas et finit en goutte près du fût.
        Les deux traits sont des splines continues ; à la taille, leur rencontre fait un angle net (comme le 3)."""
        xs = sl + 10
        yt = ASC * 0.70                                                      # le fût s'arrondit à partir d'ici
        ym = XH * 0.60                                                       # la taille
        L = 300 * cu                                                         # largeur des ventres (axe)
        montant(D, xs, 0, yt); pied(D, xs)
        haut = spline_c2([(xs, yt - 40), (xs, yt), (xs + L * 0.14, ASC - ey - 30), (xs + L * 0.50, ASC - ey),
                          (xs + L * 0.86, ASC - ey - 95), (xs + L * 0.70, ym + 75), (xs + L * 0.40, ym)], 20)
        D.trait(haut)
        bas = spline_c2([(xs + L * 0.40, ym), (xs + L * 0.80, ym - 50), (xs + L * 1.0, ym * 0.42),
                         (xs + L * 0.74, ey - ov + 4), (xs + L * 0.46, ey + 22)], 20)
        D.trait(bas)
        x_, y_ = bas[-1]
        goutte(D, x_ + w * 0.02, y_ + w * 0.08, w * 0.36, bout=[bas[-1], bas[-4], bas[-7], bas[-10]])
        return xs + L + ex + 12

    @def_("oslash")
    def _(D):
        p_, W_, _, _ = G["o"]()
        D.polys += p_; D.ligne((-14, -26), (W_ + 14, XH + 26), dt * 1.1, -28, XH + 28, ext0=False, ext1=False); return W_

    @def_("Oslash")
    def _(D):
        p_, W_, _, _ = G["O"]()
        D.polys += p_; D.ligne((-14, -26), (W_ + 14, H + 26), dt * 1.2, -30, H + 30, ext0=False, ext1=False); return W_

    # ---- LIGATURES f dessinées d'un tenant : fi fl ff ffi ffl (construire.py s'en sert telles quelles) ----------
    FRX, FRY = 120, 95                              # crochet du f (comme le « f » seul)
    PAS_F = 268 * cu                                # écart entre deux fûts liés

    def corps_f(D, xs):
        """Un f ordinaire, sans barre : fût, pied, crochet fini en goutte."""
        montant(D, xs, 0, ASC - FRY); pied(D, xs, r=sl * 1.15)
        D.trait(arc(xs + FRX, ASC - ey - FRY, FRX, FRY, 192, 54))
        goutte_arc(D, xs + FRX, ASC - ey - FRY, FRX, FRY, 40, 1, w * 0.40, k=0.15)

    def corps_f_lie(D, xs, xn):
        """Un f dont le crochet ne s'arrête pas : il devient une arche (comme celle du n) qui descend dans le fût
        suivant (en xn). À 0° le trait est vertical et a l'épaisseur d'un fût : aucun cran au raccord."""
        rx = (xn - xs) / 2; cy = ASC - ey - FRY
        montant(D, xs, 0, cy + FRY * 0.2); pied(D, xs, r=sl * 1.15)
        D.trait(arc(xs + rx, cy, rx, FRY, 192, 0) + [(xn, cy - FRY * 0.8)])
        return cy

    def barre_f(D, x0, x1):
        D.rect(x0 - sl * 1.05, XH - t, x1, XH)

    def fut_i(D, xi):
        montant(D, xi, 0, XH); pied(D, xi)
        D.poly([(xi - w / 2, XH - t), (xi - w / 2, XH), (xi + w / 2, XH + 16), (xi + w / 2, XH - t)])   # haut en léger biseau

    def fut_l(D, xl, cy):
        montant(D, xl, 0, cy); pied(D, xl)

    @def_("f_i", 0.4)
    def _(D):
        """fi : la barre du f file jusqu'au fût du i ; la goutte du f tient lieu de point."""
        xs = sl + 10; xi = xs + 262 * cu
        corps_f(D, xs); barre_f(D, xs, xi); fut_i(D, xi)
        D.chasse = (xs - sl, xi + sl)
        return xi + sl

    @def_("f_l", 0.4)
    def _(D):
        """fl : le crochet du f passe au-dessus et devient le haut du l."""
        xs = sl + 10; xl = xs + PAS_F
        fut_l(D, xl, corps_f_lie(D, xs, xl)); barre_f(D, xs, xs + sl * 1.25)
        D.chasse = (xs - sl, xl + sl)
        return xl + sl

    @def_("f_f", 0.4)
    def _(D):
        """ff : le crochet du premier f descend dans le fût du second ; une seule barre."""
        xs = sl + 10; x2 = xs + PAS_F
        corps_f_lie(D, xs, x2); corps_f(D, x2); barre_f(D, xs, x2 + sl * 1.25)
        D.chasse = (xs - sl, x2 + sl * 1.25)
        return x2 + sl * 1.25

    @def_("f_f_i", 0.4)
    def _(D):
        xs = sl + 10; x2 = xs + PAS_F; xi = x2 + 262 * cu
        corps_f_lie(D, xs, x2); corps_f(D, x2); barre_f(D, xs, xi); fut_i(D, xi)
        D.chasse = (xs - sl, xi + sl)
        return xi + sl

    @def_("f_f_l", 0.4)
    def _(D):
        xs = sl + 10; x2 = xs + PAS_F; xl = x2 + PAS_F
        corps_f_lie(D, xs, x2); fut_l(D, xl, corps_f_lie(D, x2, xl)); barre_f(D, xs, x2 + sl * 1.25)
        D.chasse = (xs - sl, xl + sl)
        return xl + sl

    # ---- LIGATURES ANCIENNES ct, st, Th (2.010 ; fonction OpenType dlig, à activer) ---------------------------
    def corps_t(D, xt, ytop):
        """Le t sans sa pointe : fût jusqu'à ytop (le pont s'y raccorde), queue et barre."""
        montant(D, xt, XH * 0.28, ytop)
        D.trait([(xt, XH * 0.28 + 40)] + arc(xt + 80, XH * 0.28, 80, XH * 0.28 - ey + ov, 180, 295)[1:])
        D.rect(xt - sl * 1.0, XH - t, xt + sl * 1.2, XH)

    def delie_haut(D, p0, xt):
        """Pont des ligatures anciennes : un délié (plume ronde fine) qui part du haut de la lettre de gauche,
        monte en une large courbe jusque près des ascendantes et redescend à la verticale dans le fût du t."""
        yj = XH * 1.22
        x0, y0 = max(plume_en(*p0), key=lambda q: q[0] - q[1] * 0.3)    # coin droit de la plume, pas son milieu
        p0 = (x0 - fin_t * 0.4, y0); x0 = p0[0]
        L = xt - x0; yh = ASC * 0.96 - fin_t
        cle = [p0, (x0 + L * 0.12, y0 + (yh - y0) * 0.58), (x0 + L * 0.50, yh),
               (xt - L * 0.07, yh - (yh - yj) * 0.30), (xt, yj + (yh - yj) * 0.28), (xt, yj)]
        e = fin_t * 1.3
        D.trait(spline_c2(cle, 24), a=e, b=e, n=16)
        return yj

    @def_("c_t")
    def _(D):
        """ct : le haut du c ne finit plus en goutte ; un délié s'en échappe, passe au-dessus et tombe dans le t."""
        Wc = 400 * cu
        cx, rx, ry = Wc / 2, Wc / 2 - ex, (XH + 2 * ov) / 2 - ey
        xt = Wc + P["sb"] * 3.6 + sl
        D.trait(arc(cx, XH / 2, rx, ry, 70, 318))
        yj = delie_haut(D, pol(cx, XH / 2, rx, ry, 74), xt)
        corps_t(D, xt, yj + 10)
        return xt + sl * 1.2

    @def_("s_t")
    def _(D):
        """st : même délié, qui part de l'épaule du s (le bec du haut disparaît)."""
        Ws = 360 * cu; ratio, a0 = 0.25, 30
        g, d, b_, h_ = ex, Ws - ex, -ov + ey, XH + ov - ey
        Ps = lambda u, v: (g + u * (d - g), b_ + v * (h_ - b_))
        ve = 1 - ratio; ca, sa = math.cos(math.radians(a0)), math.sin(math.radians(a0))
        xt = Ws + P["sb"] * 3.6 + sl
        cle = [Ps(0.84, 0.90), Ps(0.52, 1.0), Ps(0.0, ve), Ps(0.5, 0.5), Ps(1.0, 1 - ve), Ps(0.48, 0.0),
               Ps(0.5 - 0.5 * ca, 1 - ve - ratio * sa)]
        pts = spline_c2(cle, 24)
        D.trait(pts)
        x, y = pts[-1]; xb = x - ex * 0.55                                 # bec du bas, comme au s
        D.poly(enveloppe(plume_en(x, y) + [(xb, y - ey * 0.6), (xb, y + bk * 0.4), (xb + t * 0.55, y + bk * 0.4)]))
        yj = delie_haut(D, Ps(0.82, 0.92), xt)
        corps_t(D, xt, yj + 10)
        return xt + sl * 1.2

    @def_("T_h", 0.3)
    def _(D):
        """Th : la barre du T file jusqu'au h, dont le fût s'arrête sous la barre (au lieu de monter plus haut)."""
        WT = 580 * cu; xc = WT / 2
        xh = WT - 30; xr = xh + 500 * cu - 2 * sl
        D.rect(0, H - t, xh + w / 2, H); bec_bas(D, 0, H, gauche=True)
        montant(D, xc, 0, H); pied(D, xc)
        montant(D, xh, 0, H); pied(D, xh)
        cy = arche(D, xh, xr)
        montant(D, xr, 0, cy); pied(D, xr)
        return xr + sl

    # ---- SIGNES AJOUTÉS EN 2.007 : © ® £ § ± -----------------------------------------------------------------
    def plume_fine(f):
        """Un Dessin dont la plume (inclinée) est réduite d'un facteur f : pour les lettres dans © et ®."""
        P2 = dict(P); P2["na"], P2["nb"] = P["na"] * f, P["nb"] * f
        return Dessin(P2)

    def cercle_signe(D, W):
        cx, cy, R = W / 2, H / 2, W / 2 - fin_t
        D.trait(arc(cx, cy, R, R + 6, 0, 360), a=fin_t, b=fin_t, n=14)
        return cx, cy, R

    @def_("copyright")
    def _(D):
        W = H + 40; cx, cy, R = cercle_signe(D, W)
        T = plume_fine(0.55); rx, ry = R * 0.46, R * 0.52
        T.trait(arc(cx + 6, cy, rx, ry, 42, 318))
        D.polys += T.polys
        return W

    @def_("registered")
    def _(D):
        W = H + 40; cx, cy, R = cercle_signe(D, W)
        T = plume_fine(0.55); e = w * 0.55
        x0, yb, yh = cx - R * 0.30, cy - R * 0.50, cy + R * 0.50
        T.rect(x0 - e / 2, yb, x0 + e / 2, yh)
        ym = cy + R * 0.02; rb = (yh - ym) / 2 - T.ey * 0.5
        xb = cx + R * 0.05
        T.trait([(x0, yh - T.ey)] + arc(xb, (yh + ym) / 2, R * 0.26, rb, 90, -90) + [(x0, ym + T.ey * 0.3)])
        T.ligne((xb, ym), (cx + R * 0.42, yb), e * 0.95, yb, ym, ext1=True)
        T.rect(x0 - e / 2 - R * 0.10, yb, x0 + e / 2 + R * 0.10, yb + t * 0.7)
        T.rect(cx + R * 0.30, yb, cx + R * 0.56, yb + t * 0.7)
        D.polys += T.polys
        return W

    @def_("sterling")
    def _(D):
        """£ : un crochet en haut (goutte, comme le f), un fût qui descend en s'inclinant, une barre, et une base
        ondulée qui part d'une petite boucle."""
        W = 560 * cu
        cx, cy, rx, ry = W * 0.56, H * 0.72, W * 0.25, H * 0.28 - ey
        haut = arc(cx, cy, rx, ry, 30, 180)
        fut = spline_c2([pol(cx, cy, rx, ry, 170), pol(cx, cy, rx, ry, 180), (cx - rx + 4, H * 0.40),
                         (W * 0.29, H * 0.15), (W * 0.22, ey + 18)], 12)[13:]
        D.trait(haut + fut)
        goutte_arc(D, cx, cy, rx, ry, 16, 1, w * 0.40, k=0.15)
        # base : part d'une petite goutte à gauche, passe sous le pied du fût, ondule et finit relevée à droite
        base = spline_c2([(W * 0.03, ey + 34), (W * 0.12, ey + 8), (W * 0.24, ey + 16), (W * 0.40, ey + 26),
                          (W * 0.62, ey + 4), (W * 0.93, ey + 22)], 12)
        trait_goutte(D, base[::-1], w * 0.30, m=6, dx=-w * 0.04, dy=w * 0.06)
        D.rect(W * 0.06, H * 0.46 - t * 0.5, W * 0.62, H * 0.46 + t * 0.5)
        return W

    @def_("section")
    def _(D):
        """§ : deux S qui s'enchaînent ; la panse du bas du premier et celle du haut du second font la boucle du milieu."""
        W = 420 * cu; cx, cy = W / 2, H * 0.42
        rx, ry = W / 2 - ex - W * 0.05, H * 0.165
        D.trait(arc(cx, cy, rx, ry, 0, 360))                                  # la boucle du milieu
        haut = spline_c2([(W * 0.86, H * 0.86), (W * 0.52, H - ey), (W * 0.10, H * 0.79), (W * 0.50, cy + ry * 1.10),
                          (cx + rx, cy + ry * 0.35), (cx + rx, cy)], 16)
        D.trait(haut)
        D.trait([(W - x, 2 * cy - y) for x, y in haut])                       # le même, tourné d'un demi-tour
        return W

    @def_("plusminus")
    def _(D):
        W = 440 * cu; r = W / 2 - 70; yp = YC + 60                          # même chasse que + = × ÷ < >
        D.rect(40, yp - t * 0.5, W - 40, yp + t * 0.5)
        D.rect(W / 2 - t * 0.55, yp - r, W / 2 + t * 0.55, yp + r)
        D.rect(40, yp - r - 70 - t * 0.5, W - 40, yp - r - 70 + t * 0.5)
        return W

    # ---- COMPLÉMENTS DU LATIN-1 (2.008) ----------------------------------------------------------------------
    def reprendre(D, nom, s_=1.0, dx=0.0, dy=0.0):
        """Recopie le dessin d'un autre glyphe, mis à l'échelle s_ et décalé : pour les exposants, ordinaux, fractions."""
        polys, W_, _, ch = G[nom]()
        x0 = ch[0] if ch else 0
        D.polys += [[((x - x0) * s_ + dx, y * s_ + dy) for x, y in p_] for p_ in polys]
        return ((ch[1] - ch[0]) if ch else W_) * s_

    SUP = 0.60                                        # taille des exposants et des chiffres de fraction

    def exposant(D, nom, dx=0.0):
        return reprendre(D, nom, SUP, dx, H - SUP * H)

    @def_("onesuperior")
    def _(D):
        return exposant(D, "one")

    @def_("twosuperior")
    def _(D):
        return exposant(D, "two")

    @def_("threesuperior")
    def _(D):
        return exposant(D, "three")

    def fraction(D, haut, bas):
        wn = reprendre(D, haut, 0.5, 0, H * 0.5)
        D.ligne((wn - 30, 0), (wn + 150, H), dt * 1.1, 0, H)
        wd = reprendre(D, bas, 0.5, wn + 100, 0)
        return wn + 100 + wd

    @def_("onehalf")
    def _(D):
        return fraction(D, "one", "two")

    @def_("onequarter")
    def _(D):
        return fraction(D, "one", "four")

    @def_("threequarters")
    def _(D):
        return fraction(D, "three", "four")

    def ordinal(D, nom):
        s_ = 0.62
        W_ = reprendre(D, nom, s_, 0, H - (XH + ov) * s_)
        yb = H - (XH + ov) * s_ - 70
        D.rect(0, yb, W_, yb + t * 0.9)
        return W_

    @def_("ordfeminine")
    def _(D):
        return ordinal(D, "a")

    @def_("ordmasculine")
    def _(D):
        return ordinal(D, "o")

    @def_("cent")
    def _(D):
        W = reprendre(D, "c")
        D.ligne((W * 0.47, -110), (W * 0.55, XH + 110), max(t * 0.9, 14), ext0=False, ext1=False)
        return W

    @def_("yen")
    def _(D):
        W = reprendre(D, "Y")
        for y in (H * 0.20, H * 0.36):
            D.rect(W * 0.20, y - t * 0.45, W * 0.80, y + t * 0.45)
        return W

    @def_("currency")
    def _(D):
        W = 480 * cu; cx, cy = W / 2, YC; r = W * 0.27
        D.trait(arc(cx, cy, r, r, 0, 360), a=fin_t * 1.2, b=fin_t * 1.2, n=14)
        for a_ in (45, 135, 225, 315):
            u = math.radians(a_)
            D.ligne((cx + math.cos(u) * r, cy + math.sin(u) * r), (cx + math.cos(u) * (r + 85), cy + math.sin(u) * (r + 85)),
                    fin_t * 2.2, ext0=False, ext1=False)
        return W

    @def_("brokenbar")
    def _(D):
        D.rect(0, -170, t * 1.1, YC - 70); D.rect(0, YC + 70, t * 1.1, H + 40); return t * 1.1

    @def_("logicalnot")
    def _(D):
        W = 440 * cu; y = YC + 40
        D.rect(40, y - t * 0.5, W - 40, y + t * 0.5)
        D.rect(W - 40 - t * 1.1, y - 150, W - 40, y + t * 0.5)
        return W

    @def_("macron")
    def _(D):
        W = 400 * cu; D.rect(50, H + 40, W - 50, H + 40 + t * 1.1); return W

    @def_("mu")
    def _(D):
        W = reprendre(D, "u")
        D.rect(sl - w / 2, -DS, sl + w / 2, XH * 0.40)          # µ : le fût gauche du u descend
        return W

    @def_("paragraph")
    def _(D):
        """¶ : un ventre plein à gauche, deux fûts jusqu'à la ligne de base."""
        W = 560 * cu; x1, x2 = W * 0.56, W * 0.86; e1, e2 = w * 0.85, t * 1.4
        cy, ry, rx = H * 0.70, H * 0.30, x1 - W * 0.06
        D.poly([(x1, H)] + [pol(x1, cy, rx, ry, a_) for a_ in range(90, 271, 6)] + [(x1, H - 2 * ry)])
        D.rect(x1 - e1 / 2, 0, x1 + e1 / 2, H)
        D.rect(x2 - e2 / 2, 0, x2 + e2 / 2, H)
        D.rect(x1, H - t, x2 + e2 / 2, H)
        return W

    @def_("Eth")
    def _(D):
        W = reprendre(D, "D")
        D.rect(sl - sl * 0.95, H * 0.47 - t * 0.5, sl + W * 0.30, H * 0.47 + t * 0.5)
        return W

    @def_("Thorn")
    def _(D):
        W = 560 * cu; xs = sl
        montant(D, xs, 0, H); pied(D, xs); tete(D, xs, H)
        panse(D, xs, H * 0.80, H * 0.20, W)
        return W

    @def_("thorn")
    def _(D):
        W = 490 * cu; xs = sl
        tige(D, xs, -DS, ASC)
        D.rect(xs - sl, -DS, xs + sl, -DS + ts)
        conge(D, xs - w / 2, -DS + ts, -1, 1); conge(D, xs + w / 2, -DS + ts, 1, 1)
        D.anneau(xs - w / 2, -ov, W, XH + ov)
        return W

    @def_("eth")
    def _(D):
        """ð : une panse ronde, et une crosse en arc d'ellipse qui part tangente au flanc droit de la panse,
        monte jusqu'à la hauteur des ascendantes, se replie vers la gauche et finit en goutte (comme le haut du c) ;
        une barre fine la traverse."""
        W = 470 * cu
        D.anneau(0, -ov, W, XH * 0.96 + ov)
        cy = XH * 0.48
        cx2, rx2 = W * 0.42, W * 0.58 - ex
        ry2 = ASC - ey - cy
        D.trait(arc(cx2, cy, rx2, ry2, 0, 104))      # part à 0° : même point et même tangente que le flanc de la panse
        goutte_arc(D, cx2, cy, rx2, ry2, 118, -1, w * 0.36, k=0.15)
        xb, yb = pol(cx2, cy, rx2, ry2, 52)
        D.ligne((xb - W * 0.24, yb - 40), (xb + W * 0.16, yb + 26), max(t * 1.0, 15), ext0=False, ext1=False)
        return W

    # ---- EUROPE CENTRALE (2.009) : les lettres qui ne sont pas une base + accent --------------------------------
    def barre_oblique(D, xc, yc, L=None):
        L = w * 2.6 if L is None else L
        D.ligne((xc - L / 2, yc - L * 0.28), (xc + L / 2, yc + L * 0.28), max(t * 1.15, 16), ext0=False, ext1=False)

    @def_("Lslash")
    def _(D):
        W = reprendre(D, "L")
        barre_oblique(D, sl, H * 0.46)
        return W

    @def_("lslash")
    def _(D):
        W = reprendre(D, "l")
        barre_oblique(D, sl, ASC * 0.55, L=w * 2.4)
        D.chasse = (min(0, sl - w * 1.3), max(W, sl + w * 1.3))           # la barre déborde : on lui fait place
        return W

    @def_("Dcroat")
    def _(D):
        return reprendre(D, "Eth")

    @def_("dcroat")
    def _(D):
        W = reprendre(D, "d")
        xs = W - sl
        D.rect(xs - w / 2 - 110, ASC * 0.80 - t * 0.5, xs + w / 2 + 30, ASC * 0.80 + t * 0.5)
        return W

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
        # un seul trait : descend, s'enroule vers la droite puis revient à gauche, et finit en goutte
        chemin = spline_c2([(0, 2), (0, -30), (26, -52), (36, -82), (14, -108), (-26, -112)], 10)
        D.trait(chemin, a=e * 0.85, b=e * 0.85, n=24)
        bx, by = chemin[-1][0] + 2, chemin[-1][1] + e * 0.4; r = e * 1.2
        bille = [(bx + r * math.cos(u), by + r * math.sin(u)) for u in (2 * math.pi * j / 48 for j in range(48))]
        bouts = [q for p_ in chemin[-6:] for q in ((p_[0] + e * 0.85 * math.cos(u), p_[1] + e * 0.85 * math.sin(u))
                                                   for u in (2 * math.pi * j / 24 for j in range(24)))]
        D.poly(enveloppe(bille + bouts))
        return 0

    # ---- accents d'Europe centrale (2.009) ----
    @def_("caron")
    def _(D):
        c0, c1 = max(t * 0.55, 15), tw * 0.9
        D.poly([(-100, ah), (0, 0), (100, ah), (100 - c0 * 1.3, ah), (0, c1), (-100 + c0 * 1.3, ah)]); return 0

    @def_("breve")
    def _(D):
        D.trait(arc(0, ah * 0.95, 82, ah * 0.78, 196, 344), a=max(w * 0.30, 16), b=max(t * 0.5, 10), n=12); return 0

    @def_("dotaccent")
    def _(D):
        rp = max(w * 0.42, 27); D.trait([(0, rp + 8)], a=rp, b=rp); return 0

    @def_("hungarumlaut")
    def _(D):
        for x0 in (-62, 56):
            D.poly([(x0 - 30, 0), (x0 - 30 + pied_a, 0), (x0 + 34 + tw * 0.85, ah), (x0 + 34, ah)])
        return 0

    @def_("ogonek")
    def _(D):
        """Ogonek : un crochet qui pend sous la lettre, plein en haut, effilé en bas, tourné vers la droite."""
        e = max(t * 0.95, 21)
        ch = spline_c2([(0, 8), (-12, -36), (-10, -90), (22, -120), (66, -114)], 10)
        n = len(ch) - 1
        for k_, (p_, q_) in enumerate(zip(ch, ch[1:])):
            r = e * (1.30 - 0.95 * (k_ / n) ** 1.3)
            D.trait([p_, q_], a=r, b=r, n=16)
        return 0

    def petite_virgule(D, cx, cy):
        r = r_pt * 0.72
        D.trait([(cx, cy)], a=r, b=r)
        D.poly([(cx + r * 0.9, cy), (cx - r * 0.2, cy - r), (cx - r * 1.1, cy - r * 3.4), (cx + r * 0.3, cy - r * 1.8)])

    @def_("commaaccent")
    def _(D):
        petite_virgule(D, 0, -60 - r_pt * 0.72); return 0

    @def_("caronvert")
    def _(D):
        """Le caron de ď ť ľ Ľ : une petite virgule posée à droite du fût."""
        petite_virgule(D, 0, ah - r_pt * 0.72); return 0

    return G
