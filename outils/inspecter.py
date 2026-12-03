#!/usr/bin/env python3
"""Inspecte une police TrueType/OpenType : en-tête, tables, et le contenu des plus importantes.
Usage : python3 inspecter.py police.ttf [lettre]"""
import sys, struct
from fontTools.ttLib import TTFont

chemin = sys.argv[1]
lettre = sys.argv[2] if len(sys.argv) > 2 else "A"
brut = open(chemin, "rb").read()
f = TTFont(chemin)

print("== 1. L'en-tête du fichier (12 premiers octets) ==")
sfnt, nb, sr, es, rs = struct.unpack(">4sHHHH", brut[:12])
print(f"  version sfnt : {sfnt!r}  (0x00010000 = contours TrueType ; 'OTTO' = contours CFF/PostScript)")
print(f"  nombre de tables : {nb}")

print("\n== 2. Le répertoire de tables (16 octets par table) ==")
for tag, e in f.reader.tables.items():
    print(f"  {tag!r:7} offset={e.offset:6} longueur={e.length:6} somme de contrôle={e.checkSum:#010x}")

h = f["head"]
print("\n== 3. 'head' : les réglages globaux ==")
print(f"  unitsPerEm = {h.unitsPerEm}  → la grille de dessin : un em = {h.unitsPerEm} unités entières")
print(f"  boîte englobante = ({h.xMin},{h.yMin}) → ({h.xMax},{h.yMax})")
print(f"  magic = {h.magicNumber:#x} (sert à vérifier que le fichier est bien une police)")

print("\n== 4. 'hhea' / 'OS/2' : métriques verticales ==")
print(f"  ascent={f['hhea'].ascent}  descent={f['hhea'].descent}  lineGap={f['hhea'].lineGap}")
o = f["OS/2"]
print(f"  xHeight={getattr(o,'sxHeight',None)}  capHeight={getattr(o,'sCapHeight',None)}  poids={o.usWeightClass}  fsType={o.fsType} (0 = installable librement)")

print("\n== 5. 'name' : textes lisibles (auteur, licence...) ==")
for r in f["name"].names:
    if r.platformID == 3:
        print(f"  id {r.nameID:2}: {str(r)[:110]}")

print("\n== 6. 'cmap' : de caractère Unicode → numéro de glyphe ==")
cm = f.getBestCmap()
print(f"  {len(cm)} caractères couverts, {len(f.getGlyphOrder())} glyphes au total")
print(f"  exemples : " + ", ".join(f"U+{c:04X}={chr(c)!r}→{g}" for c, g in list(cm.items())[:6]))

print(f"\n== 7. 'glyf' : le contour de « {lettre} » ==")
nom = cm[ord(lettre)]
g = f["glyf"][nom]
coords, fins, flags = g.getCoordinates(f["glyf"])
print(f"  glyphe {nom!r} : {g.numberOfContours} contour(s), {len(coords)} points")
deb = 0
for i, fin in enumerate(fins):
    print(f"  contour {i}:")
    for p, fl in zip(coords[deb:fin+1], flags[deb:fin+1]):
        print(f"     {tuple(p)}  {'sur la courbe' if fl & 1 else 'point de contrôle (courbe quadratique)'}")
    deb = fin + 1
print(f"  largeur d'avance / marge gauche (hmtx) : {f['hmtx'][nom]}")

print("\n== 8. Tables « intelligentes » ==")
for t in ("GSUB", "GPOS", "GDEF", "kern"):
    if t in f:
        tb = f[t].table
        feats = sorted({fr.FeatureTag for fr in tb.FeatureList.FeatureRecord}) if getattr(tb, "FeatureList", None) else []
        print(f"  {t} : fonctionnalités = {feats}")
