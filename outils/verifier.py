#!/usr/bin/env python3
"""Contrôles de base d'une police. Usage : verifier.py police.ttf   (code de sortie 1 si échec)"""
import sys
from fontTools.ttLib import TTFont

f = TTFont(sys.argv[1]); cm = f.getBestCmap(); echecs = []
def test(ok, msg):
    print(("  OK   " if ok else "  ÉCHEC ") + msg)
    if not ok: echecs.append(msg)

TEXTE = ("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,:;!?'\"-()/$€«»—–’"
         "àâäéèêëîïôöùûüÿçÀÂÄÉÈÊËÎÏÔÖÙÛÜŸÇœŒæÆ&·\u00a0"
         "@%#+=*_[]{}<>|\\~^°×÷…‘“”‚„‹›¡¿ßøØ"
         "áãåíìñóòõúýÁÀÃÅÍÌÑÓÒÕÚÝ")
manque = sorted({c for c in TEXTE if ord(c) not in cm})
test(not manque, f"tous les caractères du jeu de base sont couverts {('— manque : ' + ''.join(manque)) if manque else ''}")
test(f.getGlyphOrder()[0] == ".notdef", "le glyphe 0 est .notdef")
test(f["OS/2"].fsType == 0, "fsType = 0 (embarquement libre)")
test(f["head"].magicNumber == 0x5F0F3CF5, "nombre magique de 'head'")
test(f["head"].unitsPerEm == 1000, "unitsPerEm = 1000")
n = {r.nameID: str(r) for r in f["name"].names if r.platformID == 3}
test(all(i in n for i in (0, 1, 2, 4, 5, 6, 13, 14)), "table name : copyright, famille, style, nom complet, version, PS, licence (texte + URL)")
test("Open Font License" in n.get(13, ""), "la licence OFL est écrite dans le fichier")
g = f["glyf"]
vides = [x for x in f.getGlyphOrder() if x not in ("space",) and g[x].numberOfContours == 0]
test(not vides, f"chaque glyphe (hors espace) a un dessin {vides if vides else ''}")
faux = []
for x in f.getGlyphOrder():
    gl = g[x]; gl.recalcBounds(g)
    if hasattr(gl, "xMin") and f["hmtx"][x][1] != gl.xMin: faux.append(x)
test(not faux, f"marge gauche (hmtx) = xMin pour tous les glyphes {faux[:5] if faux else ''}")
test(all(f["hmtx"][x][0] > 0 for x in f.getGlyphOrder()), "toutes les largeurs d'avance sont > 0")
feats = {fr.FeatureTag for t in ("GSUB", "GPOS") if t in f for fr in f[t].table.FeatureList.FeatureRecord}
test({"liga", "kern"} <= feats, "tables GSUB (liga) et GPOS (kern) présentes")
test(all(n in f.getGlyphOrder() for n in ("f_f", "f_i", "f_l", "f_f_i", "f_f_l")), "les 5 glyphes de ligature existent")
test(all(ord(c) in cm for c in "\ufb00\ufb01\ufb02\ufb03\ufb04"), "ligatures de présentation ﬀ ﬁ ﬂ ﬃ ﬄ dans la cmap")
def valeur_kern(a, b):
    ga, gb = cm[ord(a)], cm[ord(b)]
    for lk in f["GPOS"].table.LookupList.Lookup:
        for st in lk.SubTable:
            st = getattr(st, "ExtSubTable", st)
            if st.Format == 1 and ga in st.Coverage.glyphs:
                for pvr in st.PairSet[st.Coverage.glyphs.index(ga)].PairValueRecord:
                    if pvr.SecondGlyph == gb:
                        return pvr.Value1.XAdvance
    return 0
test(all(valeur_kern(a, b) < 0 for a, b in ("AV", "To", "Yo", "T.", "V,")), "crénage négatif pour AV To Yo T. V,")
test("gasp" in f and "prep" in f, "tables gasp et prep présentes (lissage)")
test(f["OS/2"].fsSelection & 0x40 and f["OS/2"].fsSelection & 0x80, "OS/2 : fsSelection REGULAR + USE_TYPO_METRICS")
import re
_v = re.search(r"Version (\d+\.\d+)", n.get(5, ""))
test(_v and abs(f["head"].fontRevision - float(_v.group(1))) < 1e-4, "head.fontRevision = version du nom")
pa = f["OS/2"].panose
test(f["OS/2"].sFamilyClass >> 8 == 1 and pa.bFamilyType == 2 and pa.bSerifStyle in range(2, 11),
     "classée serif : sFamilyClass « Oldstyle Serifs », PANOSE texte latin avec empattements")
sys.exit(1 if echecs else 0)
