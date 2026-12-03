"""Les deux polices = la même recette (glyphes.py) avec deux jeux de paramètres.

  w   épaisseur des pleins (verticales)          t   épaisseur des déliés (horizontales)
  se  débord d'un empattement au-delà du trait            ts  épaisseur d'un empattement
  dw  diagonale épaisse   dt  diagonale fine     cu  facteur de chasse (largeur des lettres)
  tb  largeur d'un bec    bk  hauteur d'un bec   ov  dépassement des formes rondes
  sb  marge latérale      XH  hauteur des minuscules
Le nom technique (ps, fichier) reste en ASCII : « ae » ; le nom affiché garde le « æ ».
Le rapport w/t est le CONTRASTE : ~5 pour le Titre (effet Didot), ~1,7 pour le Texte (lisible en petit).
"""
COMMUN = dict(H=700, ASC=745, DS=215)

TITRE = dict(COMMUN, nom="Sæmuelle Serif Titre", ps="SaemuelleSerifTitre-Regular", fichier="SaemuelleSerifTitre-Regular",
             XH=455, w=118, t=22, se=58, ts=20, dw=110, dt=24, cu=1.06, tb=24, bk=86, ov=11, sb=36, space=250)

TEXTE = dict(COMMUN, nom="Sæmuelle Serif Texte", ps="SaemuelleSerifTexte-Regular", fichier="SaemuelleSerifTexte-Regular",
             XH=500, w=66, t=38, se=40, ts=34, dw=62, dt=36, cu=1.02, tb=36, bk=62, ov=8, sb=52, space=250)

FONTES = [TITRE, TEXTE]
