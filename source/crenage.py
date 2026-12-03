"""Crénage automatique, mesuré sur les contours finis.

Principe (celui du « crénage optique ») : pour chaque paire de lettres, on mesure l'écart entre les deux
silhouettes sur toute la hauteur, ligne par ligne ; les vides plus larges qu'un plafond comptent pour le plafond.
La moyenne donne un « espace perçu ». On la compare à celle de deux lettres droites (n-n, H-H) : l'écart à
corriger devient la valeur de crénage. Plus de saisie à la main : A-V, T-o, L-T… sortent du dessin lui-même.
"""
CAP = 260        # un vide plus grand que ça compte pour ça
FORCE = 0.5     # on corrige 55 % de l'écart : le crénage optique ne doit pas écraser les lettres
MIN, MAX = -150, 20
GARDE = 38       # écart minimal à ne jamais franchir entre deux silhouettes (empattements compris)
PAS = 10         # ligne d'échantillonnage (unités)


def profil(font, nom):
    """Pour chaque ligne y : (xmin, xmax) de l'encre, par balayage des contours."""
    g = font["glyf"][nom]
    if g.numberOfContours <= 0:
        return {}
    coords, fins, _ = g.getCoordinates(font["glyf"])
    contours, d = [], 0
    for f in fins:
        contours.append(coords[d:f + 1]); d = f + 1
    res = {}
    ymin, ymax = int(g.yMin), int(g.yMax)
    for y in range(ymin // PAS * PAS + PAS // 2, ymax, PAS):
        xs = []
        for c in contours:
            for (x0, y0), (x1, y1) in zip(c, c[1:] + c[:1]):
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
        if xs:
            res[y] = (min(xs), max(xs))
    return res


def espace(pa, adv_a, pb, haut):
    """Espace perçu entre deux silhouettes, sur les lignes 0 → haut."""
    tot, n = 0.0, 0
    for y in range(PAS // 2, haut, PAS):
        if y in pa and y in pb:
            tot += min(CAP, adv_a - pa[y][1] + pb[y][0])
        else:
            tot += CAP
        n += 1
    return tot / n


def ecart_min(pa, adv_a, pb):
    """Plus petit écart horizontal réel entre deux silhouettes (None si elles ne se font jamais face)."""
    v = [adv_a - pa[y][1] + pb[y][0] for y in pa if y in pb]
    return min(v) if v else None


def espace_lignes(pa, adv_a, pb, lignes):
    """Comme espace(), mais sur des lignes choisies (celles où la ponctuation a de l'encre)."""
    tot = 0.0
    for y in lignes:
        tot += min(CAP, adv_a - pa[y][1] + pb[y][0]) if (y in pa and y in pb) else CAP
    return tot / len(lignes)


def paires(font, lettres, hauteurs):
    """lettres : {nom: type}, type = 'U' majuscule, 'l' minuscule, 'd' chiffre, 'p' ponctuation.
    Pour les lettres et chiffres : espace perçu comparé à n-n ou H-H.
    Pour la ponctuation : on ne regarde que les lignes où le signe a de l'encre, et on compare au même signe
    placé contre H (ou n) : « T. », « V, », « « A », « 1. » se resserrent, « H. » ne bouge pas."""
    H, XH = hauteurs
    adv = {n: font["hmtx"][n][0] for n in lettres}
    prof = {n: profil(font, n) for n in lettres}
    prof["H"], prof["n"] = prof.get("H") or profil(font, "H"), prof.get("n") or profil(font, "n")
    adv["H"], adv["n"] = font["hmtx"]["H"][0], font["hmtx"]["n"][0]
    plein = {"U": "U", "d": "U", "l": "l"}

    def zone(ta, tb):
        return XH if (ta == "l" and tb == "l") else H
    ref = {}
    for ta, a in (("U", "H"), ("l", "n")):
        for tb, b in (("U", "H"), ("l", "n")):
            ref[(ta, tb)] = espace(prof[a], adv[a], prof[b], zone(ta, tb))
    sortie = {}
    for a, ta in lettres.items():
        for b, tb in lettres.items():
            if ta == "p" and tb == "p":
                continue
            if ta == "p" or tb == "p":
                autre = b if ta == "p" else a
                modele = "H" if plein[lettres[autre]] == "U" else "n"
                if ta == "p":
                    lignes = sorted(prof[a]); e = espace_lignes(prof[a], adv[a], prof[b], lignes)
                    r = espace_lignes(prof[a], adv[a], prof[modele], lignes); m = ecart_min(prof[a], adv[a], prof[b])
                else:
                    lignes = sorted(prof[b]); e = espace_lignes(prof[a], adv[a], prof[b], lignes)
                    r = espace_lignes(prof[modele], adv[modele], prof[b], lignes); m = ecart_min(prof[a], adv[a], prof[b])
            else:
                pta, ptb = plein[ta], plein[tb]
                e = espace(prof[a], adv[a], prof[b], zone(pta, ptb))
                r = ref[(pta, ptb)]; m = ecart_min(prof[a], adv[a], prof[b])
            k = max(MIN, min(MAX, FORCE * (r - e)))
            k = int(round(k / 5.0)) * 5
            if m is not None:
                k = max(k, GARDE - m)           # jamais plus près que GARDE
                k = int(round(k / 5.0)) * 5
            if abs(k) >= 10:
                sortie[(a, b)] = k
    return sortie
