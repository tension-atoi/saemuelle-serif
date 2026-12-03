#!/usr/bin/env python3
"""Affiche de présentation : toute la famille en une image, mise en page éditoriale.
Usage : affiche.py dossier_des_polices sortie.png

Composition : le nom sur toute la largeur, puis trois colonnes : la famille,
le jeu de caractères composé comme du texte, Titre et Texte en situation.
Texte composé par FreeType + Raqm/HarfBuzz (ligatures et crénage actifs).
Rendu en 2× puis réduit, pour des bords nets."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

dossier, sortie = sys.argv[1], sys.argv[2]
TITRE = os.path.join(dossier, "SaemuelleSerifTitre-Regular.ttf")
TEXTE = os.path.join(dossier, "SaemuelleSerifTexte-Regular.ttf")

K = 2
LARG, HAUT = 3000, 2000
PAPIER, ENCRE, GRIS, OR = "#eee8dc", "#17140f", "#7d7466", "#9a7640"
img = Image.new("RGB", (LARG * K, HAUT * K), PAPIER)
dr = ImageDraw.Draw(img)
_cache = {}


def fonte(chemin, taille):
    cle = (chemin, taille)
    if cle not in _cache:
        _cache[cle] = ImageFont.truetype(chemin, round(taille * K), layout_engine=ImageFont.Layout.RAQM)
    return _cache[cle]


def largeur(s, chemin, taille):
    return dr.textlength(s, font=fonte(chemin, taille)) / K


def ecrire(x, y, s, chemin, taille, couleur=ENCRE, ancre="ls"):
    """(x, y) = début de la ligne de base."""
    dr.text((x * K, y * K), s, font=fonte(chemin, taille), fill=couleur, anchor=ancre)


def espace(x, y, s, taille=16, couleur=GRIS, approche=0.28, droite=False):
    """Étiquette en capitales espacées (Texte)."""
    f = fonte(TEXTE, taille)
    w = sum(dr.textlength(c, font=f) / K for c in s) + taille * approche * (len(s) - 1)
    if droite:
        x -= w
    for c in s:
        dr.text((x * K, y * K), c, font=f, fill=couleur, anchor="ls")
        x += dr.textlength(c, font=f) / K + taille * approche


def paragraphe(x, y, s, chemin, taille, mesure, interligne, couleur=ENCRE):
    """Compose au fer à gauche dans une mesure donnée ; renvoie la ligne de base suivante."""
    ligne = ""
    for mot in s.split(" "):
        essai = (ligne + " " + mot).strip()
        if largeur(essai, chemin, taille) > mesure and ligne:
            ecrire(x, y, ligne, chemin, taille, couleur); y += interligne; ligne = mot
        else:
            ligne = essai
    if ligne:
        ecrire(x, y, ligne, chemin, taille, couleur); y += interligne
    return y


# ── Le nom, en très grand, sur toute la largeur ────────────────────────────────────
MG = 140                                  # marge
X1 = LARG - MG
espace(MG, 120, "SÆMUELLE SERIF  —  SPÉCIMEN", 15, ENCRE)
espace(X1, 120, "VERSION 2.008  ·  SIL OFL 1.1", 15, GRIS, droite=True)
CORPS = 400                               # le nom remplit exactement la mesure, calé sur l'encre (pas la chasse)
g0, _, g1, _ = dr.textbbox((0, 0), "Sæmuelle Serif", font=fonte(TITRE, CORPS), anchor="ls")
CORPS = CORPS * (X1 - MG) / ((g1 - g0) / K)
g0 = dr.textbbox((0, 0), "Sæmuelle Serif", font=fonte(TITRE, CORPS), anchor="ls")[0] / K
ecrire(MG - g0, 560, "Sæmuelle", TITRE, CORPS)
ecrire(MG - g0 + largeur("Sæmuelle ", TITRE, CORPS), 560, "Serif", TITRE, CORPS, OR)
dr.line([(MG * K, 700 * K), (X1 * K, 700 * K)], fill=ENCRE, width=K)

# ── Trois colonnes ──────────────────────────────────────────────────────────────────
GOUT = 80
COL = (X1 - MG - 2 * GOUT) / 3
c1, c2, c3 = MG, MG + COL + GOUT, MG + 2 * (COL + GOUT)
yh = 820
for x, s in ((c1, "01  LA FAMILLE"), (c2, "02  LE JEU DE CARACTÈRES"), (c3, "03  EN SITUATION")):
    espace(x, yh, s, 14, OR)

# 01 : la famille
ecrire(c1, yh + 120, "Titre & Texte", TITRE, 100)
y = paragraphe(c1, yh + 210, "Sæmuelle porte le nom de l'artisane, et lui ressemble : élégante sans raideur, un brin fantasque, "
               "avec cette part de féerie qui fait d'un bijou un petit conte. Titre pour les noms, Texte pour lire.",
               TEXTE, 26, COL, 40, ENCRE)
y += 70
for nom, chemin in (("Titre", TITRE), ("Texte", TEXTE)):
    ecrire(c1, y + 140, "Rg", chemin, 190)
    ecrire(c1 + 300, y + 80, nom, TITRE, 48)
    espace(c1 + 300, y + 124, "FÛTS 100  ·  CONTRASTE FORT" if chemin == TITRE else "FÛTS 70  ·  ŒIL PLUS GRAND", 12)
    y += 260

# 02 : le jeu, composé comme du texte
y = yh + 110
for s, taille in (("ABCDEFGHIJKLM NOPQRSTUVWXYZ", 62),
                  ("abcdefghijklm nopqrstuvwxyz", 62),
                  ("0123456789 & æ Æ œ Œ ø Ø", 62),
                  ("fi fl ff ffi ffl", 62),
                  ("àâäéèêëîïôöùûüÿç ñãå ÀÉÈÇÑ", 40),
                  ("¡¿ «‹›» “”‘’ @ € $ % # * / ( ) [ ] { } + × ÷ = < > ° … — –", 40)):
    y = paragraphe(c2, y, s, TITRE, taille, COL, taille * 1.34)
    y += 8

# 03 : en situation
ecrire(c3, yh + 150, "Aurore", TITRE, 170)
ecrire(c3, yh + 225, "Alliance, or jaune 18 k  ·  1 250,00 $", TITRE, 38, GRIS)
y = yh + 330
for taille, interl in ((28, 43), (21, 32), (16, 24)):
    y = paragraphe(c3, y, "Des courbes qui s'enroulent comme un sortilège, des gouttes qui perlent au bout des traits, "
                   "des empattements fins comme un fil d'or : fantasque, féerique, et pourtant toujours élégante, "
                   "comme les pièces nées de ses mains.",
                   TEXTE, taille, COL, interl)
    y += 40
y += 30
dr.line([(c3 * K, y * K), ((c3 + 60) * K, y * K)], fill=OR, width=K)
paragraphe(c3, y + 70, "À l'image de l'artisane qui l'a inspirée, cette police garde encore quelques caractères bruts. "
           "Le temps et les souvenirs sauront la polir.", TITRE, 34, COL, 50, GRIS)

# pied
dr.line([(MG * K, 1890 * K), (X1 * K, 1890 * K)], fill=ENCRE, width=K)
espace(MG, 1930, "189 GLYPHES  ·  LATIN-1  ·  LIGATURES  ·  CRÉNAGE OPTIQUE", 13)
espace(X1, 1930, "SP JOAILLERIE  2026", 13, ENCRE, droite=True)

img = img.resize((LARG, HAUT), Image.LANCZOS)
img.save(sortie, optimize=True)
print("OK :", sortie, img.size)
