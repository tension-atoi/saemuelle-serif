# 1. Anatomie d'une police : dissection d'Italiana

> Objet d'étude : **Italiana** (Santiago Orozco, 2011), licence **SIL OFL 1.1**, distribuée par Google Fonts.
> Fichier : [`etude/Italiana-Regular.ttf`](../etude/Italiana-Regular.ttf) (27 184 octets).
> Aucune police commerciale n'a été ouverte, copiée ou imitée : on étudie une police dont la licence **autorise** l'étude, la modification et la redistribution.
> Les chiffres ci-dessous sortent de [`outils/inspecter.py`](../outils/inspecter.py) ; ils sont reproductibles.

## Réponse courte : « pourquoi un double-clic sur ce fichier ouvre une police ? »

Un `.ttf` n'est ni une image ni un programme : c'est une **petite base de données binaire** (format *SFNT*). Windows, macOS ou Linux la lisent de la même façon :

1. l'extension `.ttf` / `.otf` est associée au visionneur de polices ;
2. le visionneur lit l'en-tête, retrouve la table `name` (le nom « Italiana », l'auteur, la licence) ;
3. pour l'aperçu « Abc », il demande à la table `cmap` quel glyphe correspond à chaque caractère, puis dessine les contours stockés dans `glyf`.

« Installer » = copier le fichier dans le dossier de polices du système (sous Windows `C:\Windows\Fonts`, ou `%LOCALAPPDATA%\Microsoft\Windows\Fonts` pour un seul utilisateur). Il n'y a rien d'exécutable dans une police : le système ne fait que **lire des tables**.

## L'en-tête : 12 octets

| Champ | Valeur | Sens |
|---|---|---|
| `sfntVersion` | `0x00010000` | contours TrueType (`OTTO` = contours PostScript/CFF) |
| `numTables` | 15 | nombre de tables |
| (+ 3 champs) | | aide à la recherche binaire dans le répertoire |

Puis vient le **répertoire de tables** : 16 octets par table = *nom (4 lettres), somme de contrôle, décalage dans le fichier, longueur*. Le logiciel ne lit que les tables dont il a besoin, en sautant directement à leur décalage. **C'est pour cela que le format est « packagé » ainsi** : un seul fichier, accès direct, extensible (on peut ajouter une table sans casser les autres).

## Les 15 tables d'Italiana, par poids

| Table | Octets | Rôle | Modifiable ? |
|---|---:|---|---|
| `glyf` | 17 462 | **les contours** de chaque glyphe (64 % du fichier) | oui, c'est le dessin |
| `GPOS` | 6 302 | positionnement : ici le **crénage** (`kern`) | oui |
| `name` | 946 | textes : famille, auteur, version, **licence** | oui |
| `hmtx` | 856 | largeur d'avance + marge gauche de chaque glyphe | oui |
| `post` | 462 | noms PostScript des glyphes | oui |
| `loca` | 430 | index : où commence chaque glyphe dans `glyf` | recalculée |
| `cmap` | 180 | Unicode → numéro de glyphe | oui |
| `OS/2` | 96 | poids, hauteurs, **`fsType`** (droits d'embarquement), plages Unicode | oui |
| `maxp` | 32 | maxima (nb de glyphes, de points) pour allouer la mémoire | recalculée |
| `hhea` | 36 | métriques verticales (ascendante, descendante) | oui |
| `head` | 54 | réglages globaux : **`unitsPerEm`**, boîte englobante, date | cf. ci-dessous |
| `GDEF`, `GSUB` | 22 / 24 | classes de glyphes ; substitutions (vide ici : pas de ligature) | oui |
| `prep`, `gasp` | 7 / 8 | restes d'*hinting* (consignes de rendu pixel) | ignorables |

## Ce qui est « figé » et ce qui est « libre »

- **`unitsPerEm = 1000`** : la grille de dessin. Tout est en **entiers** sur cette grille (la lettre `R` d'Italiana culmine à 700, sa hauteur de capitale). Changer la grille déforme tout : c'est le vrai « figé ».
- **L'ordre des glyphes** : un glyphe est désigné par son **numéro** (0, 1, 2…) dans `glyf`, `hmtx`, `loca`. Le `cmap` fait le lien caractère → numéro. Le glyphe 0 est toujours `.notdef` (le rectangle « manquant »).
- **Les sommes de contrôle** et `head.checkSumAdjustment` sont recalculées à chaque enregistrement : un fichier modifié à la main (éditeur hexadécimal) est rejeté tant qu'elles ne sont pas refaites. Les outils s'en chargent.
- **Le `.ttf` est un fichier *compilé***, comme un `.exe`. Les dessins éditables vivent dans un *source* (UFO, `.glyphs`, `.sfd`…) que l'on compile. Italiana a été exportée depuis FontLab (`name` n° 3 : `FONTLAB:OTFEXPORT`) : la trace de l'outil est restée dans le fichier.

## Un glyphe de l'intérieur : le « R »

```
glyphe 'R' : 2 contour(s), 23 points
  contour 0 (extérieur) :  (70,692) sur la courbe · (186,700) contrôle · (275,700) sur la courbe · …
  contour 1 (le trou)   :  (275,690) · (217,690) contrôle · (153,683) · …
largeur d'avance 601 · marge gauche 70
```

- Un glyphe = **un ou plusieurs contours fermés**, chacun une suite de points.
- Dans TrueType, les courbes sont des **B-splines quadratiques** : un point « de contrôle » (hors courbe) tire la courbe entre deux points « sur la courbe » (le format PostScript/CFF, lui, utilise des courbes de Bézier cubiques).
- Le sens du contour compte : l'extérieur tourne dans un sens, les trous dans l'autre. Le rendu utilise la règle du **nombre d'enroulement** pour savoir ce qui est plein.
- Les accents (`é`, `à`…) ne sont pas recopiés : un glyphe peut être un **composite** = « le glyphe `e` + le glyphe `acute` décalé de (dx, dy) ». C'est ce que fait Sæmuelle Serif.

## Les formats voisins

| Format | Particularité |
|---|---|
| **TTF** | SFNT + contours quadratiques (`glyf`), hinting riche ; le standard Windows |
| **OTF** | SFNT + contours cubiques (`CFF`/`CFF2`) ; Adobe/Microsoft, 1996 ; norme ISO/IEC 14496-22 |
| **WOFF / WOFF2** | le même SFNT **compressé** (zlib / Brotli) pour le web ; norme W3C. Sæmuelle Serif Titre : 21 724 → 8 480 octets |
| **Polices variables** | une table `fvar` + des deltas (`gvar`) : un fichier, tous les poids |
| **UFO / .glyphs** | *sources* éditables, pas des polices installables |

## Reproduire

```bash
pip install fonttools
python3 outils/inspecter.py etude/Italiana-Regular.ttf R      # tout ce qui précède
python3 -m fontTools.ttx -t cmap -o - etude/Italiana-Regular.ttf | head -40   # une table en XML
```
