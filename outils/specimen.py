#!/usr/bin/env python3
"""Rend un spécimen PNG avec FreeType + Raqm/HarfBuzz (ligatures et crénage actifs). Usage : specimen.py police.ttf sortie.png"""
import sys
from PIL import Image, ImageDraw, ImageFont
ttf, out = sys.argv[1], sys.argv[2]
lignes = [
 (110, "ABCDEFGHIJKLM"), (110, "NOPQRSTUVWXYZ"),
 (110, "abcdefghijklm"), (110, "nopqrstuvwxyz"),
 (110, "0123456789 $ € ? ! & · æ Æ"), (110, "É È Ê Ë À Ç Ï Î Ô Ü Ÿ Ñ Å Ø ß"), (110, "é è ê ë à â ç î ï ô ù û ü ÿ ñ ã"),
 (90,  "@ % # + = * _ [ ] { } < > | ~ ^ ° × ÷ … ¡ ¿ ‘ “ ” ‹ ›"),
 (110, "fi fl ff ffi ffl · AVATAR Tonneau"),
 (70,  "« Sæmuelle » — l'or, l'argent ; 1 250,00 $"),
 (40,  "Le vif zéphyr jubile sur les kumquats du clown gracieux."),
]
img = Image.new("RGB", (1900, 1600), "#fbf8f1"); dr = ImageDraw.Draw(img); y = 30
for taille, texte in lignes:
    dr.text((40, y), texte, font=ImageFont.truetype(ttf, taille, layout_engine=ImageFont.Layout.RAQM), fill="#1d1a14"); y += int(taille * 1.45)
img.save(out)
