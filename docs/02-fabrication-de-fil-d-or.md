# 2. Fabrication de « Fil d'Or »

Fil d'Or est une police **monoligne** (trait d'épaisseur constante, 70/1000 em) dont les extrémités et les angles sont **taillés en octogone**, comme une pierre facettée. Elle a été dessinée **en code** : aucun éditeur graphique, aucun contour copié.

## Chaîne de fabrication

```
source/dessins.py        ← les lettres : des polylignes (lignes centrales du trait)
        │
source/construire.py     ← trait → rectangles + octogones → contours (fontTools)
        │                    → assemblage des 10 tables (FontBuilder)
        │                    → fusion des chevauchements (skia-pathops)
        ▼
fonts/FilDor-Regular.ttf   (11 720 octets, 123 glyphes)
fonts/FilDor-Regular.woff2 (4 476 octets, pour le web)
```

Reconstruire : `pip install fonttools brotli skia-pathops && python3 source/construire.py`.

## Idées clés

1. **Un trait = une ligne + une épaisseur.** Chaque segment devient un rectangle, chaque sommet un octogone. Les formes se recouvrent ; `removeOverlaps` les fusionne en contours propres (un `o` = 2 contours, comme dans Italiana).
2. **La grille** : `unitsPerEm = 1000`, base 0, hauteur x 500, capitales 700, ascendantes 725, descendantes −200. Les lignes centrales sont décalées de 35 (demi-trait) pour que le dessin touche exactement ces repères.
3. **Les accents sont des composants.** `é` = `e` + `acute` décalé de `largeur/2 − 200`. Pour une capitale, l'accent est monté de 230. `î` et `ï` utilisent un `ı` sans point (`dotlessi`) pour ne pas empiler le point et l'accent.
4. **Les ligatures `œ`/`Œ`** collent deux dessins : le montant droit du premier = le montant gauche du second.
5. **10 tables seulement** : `head hhea maxp OS/2 hmtx cmap loca glyf name post`. C'est le minimum viable ; Italiana en a 15 (crénage `GPOS`, `GDEF`, `GSUB`, hinting).

## Pièges rencontrés (notés pour l'honnêteté de la trace)

- **Marges perdues.** Premier rendu : lettres collées. Cause : `removeOverlaps` recale chaque glyphe sur la marge gauche *déclarée* dans `hmtx`, qui valait 0. Correctif : déclarer `lsb = xMin` **avant** la fusion, puis la recalculer après. C'est une illustration de la dépendance entre `hmtx` et `glyf`.
- **Points parasites à 1 unité** (`(394,80)`, `(394,79)`) venant d'octogones à sommets flottants arrondis. Correctif : octogone à sommets entiers `(±35,±15)`.
- **Glyphes manquants.** Le premier spécimen affichait un rectangle à la place de `—` et `œ`, ce qui est exactement le rôle de `.notdef`. Ajoutés ensuite.

## Limites connues / pistes

- **Pas de crénage** (`GPOS`) : l'espacement est fixe par glyphe (`AV`, `To`… se verraient avec un crénage).
- **Pas de hinting** : lisible à l'écran moderne, moins pixel-parfait à 9 px.
- Petits crans aux jonctions diagonales (visibles à très grande taille).
- Un seul poids. Piste : police **variable** (axe d'épaisseur : il suffit de faire varier `EPAISSEUR`).
- Couverture : A–Z, a–z, 0–9, ponctuation courante, `$ €`, `« »`, `— –`, accents français, `œ`.
  Manquent notamment `& @ % # + = * _ [ ] { }` et les autres langues.
- Validation faite : aller-retour `ttx`, lecture FreeType (Pillow), `fc-scan`. Non faite : Font Bakery / OTS (à lancer avant de publier ailleurs que sur GitHub).
