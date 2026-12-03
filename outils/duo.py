#!/usr/bin/env python3
"""Spécimen « en situation » : titre en Sæmuelle Serif Titre, texte courant en Sæmuelle Serif Texte, à taille de lecture.
Usage : duo.py dossier_fonts sortie.png"""
import sys, textwrap
from PIL import Image, ImageDraw, ImageFont
d, out = sys.argv[1], sys.argv[2]
T = lambda s: ImageFont.truetype(f"{d}/SaemuelleSerifTitre-Regular.ttf", s)
X = lambda s: ImageFont.truetype(f"{d}/SaemuelleSerifTexte-Regular.ttf", s)
encre, or_ = "#1d1a14", "#9a7b3c"
im = Image.new("RGB", (1600, 1180), "#fbf8f1"); dr = ImageDraw.Draw(im)
dr.text((80, 60), "ATELIER · JOAILLERIE · SUR MESURE", font=X(22), fill=or_)
dr.text((74, 100), "Sæmuelle", font=T(150), fill=encre)
dr.text((80, 270), "Bagues, alliances & créations sur mesure", font=T(52), fill=encre)
para = ("Chaque pièce naît d'un dessin à la main, puis prend forme à l'établi : l'or est fondu, étiré, "
        "façonné. Nous choisissons nos pierres une à une, pour leur éclat autant que pour leur histoire. "
        "Une alliance n'est pas un objet comme les autres ; c'est une promesse qu'on porte chaque jour.")
y = 380
for taille in (30, 22, 16):
    dr.text((80, y), f"Texte {taille} px", font=X(14), fill=or_); y += 24
    for ligne in textwrap.wrap(para, width=int(2300 / taille)):
        dr.text((80, y), ligne, font=X(taille), fill=encre); y += int(taille * 1.55)
    y += 26
dr.text((80, y + 10), "Bague « Aurore » — or jaune 18 k, diamant 0,30 ct", font=T(40), fill=encre)
dr.text((80, y + 66), "1 250,00 $  ·  Réf. 2026-117", font=X(26), fill=or_)
im.save(out)
