"""Les deux polices = la même recette (glyphes.py) avec deux jeux de paramètres. Direction : Garamond (Garalde).

  H   hauteur des capitales      XH  hauteur des minuscules (petite chez Garamond)
  ASC ascendantes (dépassent les capitales, comme chez Garamond)          DS  descendantes
  w   épaisseur des fûts         nb  demi-épaisseur la plus fine de la plume
  ang inclinaison de la plume : l'AXE OBLIQUE (0 = Didot, ≈ 20-25 = Garamond)
  t   épaisseur des barres (E, H, A…)    ts  épaisseur des empattements
  se  débord d'un empattement au-delà du fût (adouci par un congé)
  dw / dt  diagonales pleine / déliée    cu  facteur de chasse    ov  dépassement des formes rondes
  tb / bk  largeur / hauteur des becs     sb  marge latérale

Le nom technique (ps, fichier) reste en ASCII : « ae » ; le nom affiché garde le « æ ».
"""
from moteur import plume_pour

COMMUN = dict(H=650, ASC=720, DS=230, ang=22)


def _plume(P):
    P["na"] = plume_pour(P["w"], P["nb"], P["ang"])
    return P


TITRE = _plume(dict(COMMUN, nom="Sæmuelle Serif Titre", description="Sæmuelle Serif Titre : Garamond plein et contrasté, dessiné en code à la plume large, pour titres et logos. Libre, SIL OFL 1.1.", ps="SaemuelleSerifTitre-Regular", fichier="SaemuelleSerifTitre-Regular",
                    XH=405, w=100, nb=11, t=30, ts=20, se=48, dw=94, dt=40, cu=1.0, tb=24, bk=84, ov=12, sb=34, space=240))

TEXTE = _plume(dict(COMMUN, nom="Sæmuelle Serif Texte", description="Sæmuelle Serif Texte : Garamond plus léger et ouvert, dessiné en code à la plume large, pour paragraphes et prix. Libre, SIL OFL 1.1.", ps="SaemuelleSerifTexte-Regular", fichier="SaemuelleSerifTexte-Regular",
                    XH=425, w=70, nb=15, t=30, ts=24, se=38, dw=68, dt=36, cu=1.03, tb=30, bk=62, ov=9, sb=46, space=240))

FONTES = [TITRE, TEXTE]
