"""Planche complète : tous les caractères dans une grille, avec la ligne de base.
Usage : planche.py police.ttf sortie.png "titre"
"""
import sys
from PIL import Image, ImageDraw, ImageFont
ttf, out, titre = sys.argv[1:4]
rangs = ["ABCDEFGHIJKLM","NOPQRSTUVWXYZ","abcdefghijklm","nopqrstuvwxyz",
         "0123456789&@ß","ÆæŒœØøÇçÉèêëñ","fifl.,;:!?¡¿'\"","«»‹›“”‘’()[]{}","-–—/\\|*#%+=<>","~^°×÷…_$€£©®§±","¢¤¥¦ª¬¯µ¶¹²³º","¼½¾ÐðÞþ\uFB00\uFB03\uFB04","ĄąĘęŁłĆćŃńŚśŹź","ŻżČčĎďĚěŇňŘřŠš","ŤťŮůŽžĹĺĽľŐőŰű","ĐđĂăŞşȘșȚțĞğİ",["ct","st","Th"]]
C, T = 220, 150
f = ImageFont.truetype(ttf, T, layout_engine=ImageFont.Layout.RAQM)
pe = ImageFont.truetype(ttf, 30)
W = 14*C+80; H = len(rangs)*C+160
im = Image.new("L", (W, H), 255); d = ImageDraw.Draw(im)
d.text((40, 40), titre, font=ImageFont.truetype(ttf, 56), fill=60)
for i, r in enumerate(rangs):
    if isinstance(r, list): cells = r                     # ligatures conditionnelles (dlig)
    else: cells = [r[:2], r[2:4]] + list(r[4:]) if r.startswith("fifl") else list(r)
    for j, ch in enumerate(cells):
        x, y = 40+j*C, 130+i*C
        d.rectangle((x, y, x+C-6, y+C-6), outline=220)
        d.line((x+4, y+C-50, x+C-10, y+C-50), fill=232)   # ligne de base
        d.text((x+(C-6)/2, y+C-50), ch, font=f, fill=0, anchor="ms", features=["dlig"] if isinstance(r, list) else None)
        d.text((x+8, y+4), ch, font=pe, fill=170)
im.save(out)
