# 2. Fabrication de « Sæmuelle Serif » : deux polices, une seule recette

| | **Sæmuelle Serif Titre** | **Sæmuelle Serif Texte** |
|---|---|---|
| Usage | titres, logo, affiches | paragraphes, prix, interface |
| Esprit | Garamond (Garalde) plein, pour les grands corps | Garamond plus léger et plus ouvert, lisible en petit |
| Plein (`w`) · délié le plus fin (`2×nb`) | 100 · 22 | 70 · 30 |
| Axe (inclinaison de la plume `ang`) | 22° | 22° |
| Capitales / minuscules / ascendantes | 650 / 405 / 720 | 650 / 425 / 720 |
| Fichier | `SaemuelleSerifTitre-Regular.ttf` (40,1 Ko) · `.woff2` (12,8 Ko) | `SaemuelleSerifTexte-Regular.ttf` (41,8 Ko) · `.woff2` (13,2 Ko) |

Les deux s'inspirent du *Grimoire*, le système graphique de la bijouterie, qui associe Cormorant Garamond (titres fins) et EB Garamond (texte). **Aucun contour n'est tiré de ces polices** : elles n'ont servi que de direction d'ambiance.

![les deux polices en situation](duo.png)

## Le principe : une plume large, simulée

Un calligraphe qui écrit avec une plume plate obtient des pleins et des déliés **sans y penser** : la plume est large dans un sens et fine dans l'autre. On fait la même chose en code :

```
plume = ellipse (demi-axes na × nb), INCLINÉE de ang = 22°
trait = la plume balayée le long d'une ligne centrale (enveloppe convexe de la plume à chaque pas)
```

- Tenue à plat (0°), la plume donne un axe vertical : c'est le Didot (version précédente de ce projet).
- Tenue **en biais**, elle donne l'**axe oblique** des Garalde : les déliés d'un `o` passent en haut à gauche et en bas à droite. C'est le premier trait qui fait « Garamond ».
- `plume_pour(w, nb, ang)` calcule la longueur de plume pour qu'un fût vertical fasse exactement `w`.
- Le reste de la signature Garamond, recette par recette : **empattements à congés** (adoucis vers le fût), **têtes en biseau** des minuscules (`b d h i k l m n p r u`), **becs** triangulaires (C, E, F, G, L, S, T, Z), **gouttes** au bout des `a c f r y`, `a` à deux étages, `g` à deux panses, `e` à petit œil haut, **petite hauteur des minuscules** et ascendantes qui **dépassent** les capitales.
- Les **diagonales** (A, V, W, K, X…) sont des traits d'épaisseur fixe, l'une pleine, l'autre déliée, prolongées puis **coupées net** à la ligne de base.

Changer quelques nombres dans `source/fontes.py` change toute la police. C'est ainsi que Titre et Texte sortent de la **même recette** (`source/glyphes.py`).

## Chaîne de fabrication

```
source/fontes.py     ← 2 jeux de paramètres (Titre, Texte)
source/glyphes.py    ← 1 recette par glyphe : montants, panses, arcs, empattements, accents
source/moteur.py     ← la plume : balayage, enveloppes convexes, découpe, ellipses
        │
source/crenage.py    ← mesure l'espace perçu entre chaque paire de lettres → valeurs de crénage
source/construire.py ← polygones → contours TrueType → fusion (skia-pathops)
        │               → accents composites, œ/Œ, .notdef → 10 tables → TTF + WOFF2
        ▼
fonts/SaemuelleSerifTitre-Regular.{ttf,woff2}   fonts/SaemuelleSerifTexte-Regular.{ttf,woff2}   (132 glyphes chacune, avec GSUB + GPOS)
```

## Ce que l'œil a corrigé (journal de mise au point)

Chaque défaut ci-dessous a été vu sur un rendu, puis corrigé dans le code. C'est la partie la plus instructive. (1 à 7 : version Didot, toujours valables ; 8 à 11 : passage au Garamond ; 12 à 15 : reprises de G, K, k, R, 5 et des accents.)

1. **Empattements invisibles.** Leur longueur était mesurée depuis le *centre* du trait : avec un plein épais, l'empattement ne débordait presque pas. Il est maintenant mesuré depuis le *bord* (`se`).
2. **Trous après `t` et `f`.** Les largeurs étaient fixées à la main. Elles sont maintenant **calculées sur le dessin réel** (boîte englobante + marges).
3. **Le `4` empiétait sur le `3`** : sa diagonale était prolongée au-delà du bord gauche.
4. **Le `y`** : le plein s'arrêtait à côté du délié. On calcule désormais le point exact où le délié croise la ligne de base, et le plein y aboutit.
5. **« ob jet », « f orme »** : le crochet du `j` et le chapeau du `f` comptaient dans la largeur. En typographie, ils **débordent** sur la lettre voisine. Les recettes déclarent maintenant leur `chasse` (la zone qui compte pour l'espacement).
6. **`&` et `·` manquants**, repérés seulement dans le spécimen « en situation ». D'où l'intérêt de tester un vrai texte, pas seulement l'alphabet.

7. **Le nom exigeait un glyphe.** « Sæmuelle » s'écrit avec un **æ** que la police n'avait pas : une police doit d'abord savoir écrire son propre nom. Le `æ` garde la panse et le fût du `a`, et le `e` vient se poser **sur ce fût partagé**. Le `Æ` fait monter la jambe fine du `A` jusqu'au fût du `E`.

### Passage au Garamond

La première version serif était un Didot. Jugée pas assez belle, elle a été redessinée vers Garamond. Ce que ce changement a appris :

8. **Incliner la plume ne suffit pas.** Avec l'axe oblique, les bouts de plume (des ellipses penchées) dépassent en petites encoches là où un arc rejoint un fût. Les arcs (n, m, h, u, U, J, f) **débordent maintenant de 10-12° dans le fût**, ce qui cache la jonction.
9. **Pas de congés sous les diagonales.** Un congé est fait pour un fût vertical ; sous un `V` ou un `A`, il flottait à côté du trait. Les 14 empattements diagonaux sont posés sans congé.
10. **Le `U`**, plein à gauche, délié à droite : balayer une plume épaisse jusque dans un fût fin laissait toujours un ergot. La panse est désormais dessinée comme un **croissant exact** : bord extérieur elliptique, épaisseur fonction de l'angle (pleine en bas à gauche, déliée en remontant). La plume simulée n'est pas obligatoire partout : quand elle ne suffit pas, on dessine la forme.
11. **Barre du `e`** et **becs du `S`** : la barre dépassait de la panse, les petits rectangles terminaux du `S` flottaient. Barre raccourcie, rectangles supprimés : l'arc seul, bien orienté, suffit.
12. **`K` et `k` : un ergot à la naissance de la jambe.** Une jambe tirée au trait épais a un bout carré dont un coin dépassait du bras. La jambe est maintenant coupée *le long de l'axe du bras* (`branche()`), donc entièrement noyée dedans. Même principe pour la jambe du `R` : son haut est coupé à plat, dans la panse.
13. **`G` : trois pièces qui ne se rejoignaient pas.** Arc, fût et congé étaient posés séparément. L'arc remonte désormais jusqu'à 344° et le fût *prolonge* sa courbe (même épaisseur, même axe), avec l'empattement tourné vers la gauche.
14. **Accents trop petits, trop hauts, mal pointés.** Ils sont maintenant dessinés posés sur y = 0 (aigu et grave : pointe fine en bas, haut plus plein ; circonflexe : chevron plus épais au sommet ; tréma : points plus gros) et `construire.py` les monte à 58 unités au-dessus de la hauteur de la lettre (x-height ou capitale). Avant, sur une capitale, l'accent sortait du cadre. La cédille est un vrai crochet qui continue sa tige.
15. **Le `5`** : fût et panse ne se rencontraient pas. Le fût s'arrête maintenant exactement où la panse commence.

## Ligatures et crénage

Ce sont les deux tables qui font passer d'un alphabet à une police **de composition**.

**Ligatures (`GSUB`, fonction `liga`).** Quand `f` précède `i`, la boule du `f` percutait le point du `i`. La règle `sub f i by f_i;` remplace la paire par un glyphe unique : le `i` perd son point, et le crochet du `f` passe au-dessus. Dans `fl`, `ffl`, le crochet se raccorde au biseau du `l`; dans `ff`, les deux `f` partagent barre et crochet. Cinq glyphes : `f_f f_i f_l f_f_i f_f_l`, aussi accessibles par U+FB00 à U+FB04. Elles sont fabriquées dans `construire.py` en posant les dessins existants les uns sur les autres (`poser()`), sans nouveau dessin.

**Crénage (`GPOS`, fonction `kern`).** Un crénage ne se saisit pas à la main (2 704 paires de lettres, deux polices). `source/crenage.py` le **mesure** sur les contours finis :
1. pour chaque paire, il balaie les deux silhouettes ligne par ligne et note l'écart horizontal ;
2. un vide plus large que 260 unités compte pour 260, sinon un grand trou sous le bras d'un `T` écraserait tout ;
3. la moyenne est l'« espace perçu », comparée à celle de `n-n` ou `H-H` ;
4. on corrige la moitié de la différence (corriger tout écrase les lettres), arrondi à 5 unités, jamais en dessous de 38 unités d'écart réel pour que deux empattements ne se touchent jamais.

Les lettres accentuées héritent des valeurs de leur lettre de base (`é` comme `e`). Au total : environ 1 800 paires de base, 5 000 paires de glyphes. Résultat visible : `AV`, `AT`, `TA`, `LT`, `To`, `Yo`, `WA` se resserrent, `AR` reste propre.

**Piège rencontré.** Mon premier rendu de contrôle ignorait les trous (le `o` sortait plein, le `é` disparaissait) : les contours composites et les contreformes ont besoin du bon remplissage. Le test fiable est de laisser HarfBuzz faire (Pillow avec `Layout.RAQM`) et de comparer `-kern -liga` à la version complète.

## Le nom : Sæmuelle Serif

- **æ** (U+00E6) est une vraie lettre, pas un effet graphique : il se tape, se cherche et se copie comme tel.
- Le **nom affiché** (table `name`, n° 1 et 4) garde le `æ`. Le **nom PostScript** (n° 6) et les fichiers s'écrivent `SaemuelleSerif…`, car ce champ n'admet que l'ASCII. Vérifié : Mac (MacRoman) et Windows (UTF-16) affichent bien « Sæmuelle Serif Titre ».
- « Serif » laisse la place à une future « Sæmuelle Sans ».
- Les noms **« Sæmuelle » et « Saemuelle » sont réservés** dans la licence OFL (voir [03](03-licences-et-droits.md)).

## Premier essai (v1) : facettes

La v1 était une police monoligne à extrémités octogonales, sans empattements ni contraste ([`essais/v1-facettes/`](../essais/v1-facettes/)). Elle a servi à apprendre la chaîne : composites, `.notdef`, marges `hmtx`/`glyf`. Ses deux pièges restent valables :
- `removeOverlaps` recale chaque dessin sur la marge déclarée dans `hmtx` : il faut déclarer `lsb = xMin` **avant** la fusion ;
- des sommets flottants arrondis créent des points parasites à 1 unité d'écart.

La direction a ensuite changé pour se rapprocher de l'identité serif de la bijouterie.

## Limites connues / suites possibles

- **Crénage seulement entre lettres** : pas de paires avec chiffres, ponctuation ou guillemets (`1.`, `« A`).
- **Ligatures limitées à f** : `fi fl ff ffi ffl`. Pas de `ct`, `st` ni de `Th`.
- **Contours polygonaux** : les courbes sont faites de petits segments (tous les 6°), invisibles à l'usage mais pas « purs ». Une étape suivante serait d'en tirer de vraies courbes quadratiques.
- **Pas de hinting**, un seul style chacune (pas d'italique ni de gras).
- Couverture : A–Z a–z 0–9, ponctuation courante, `& · $ € « » — –`, accents français, `œ Œ æ Æ`. Manquent `@ % # + = * _ [ ] { }` et les autres langues.
- Validation faite : `outils/verifier.py` (10 contrôles), aller-retour `ttx`, rendu FreeType. Non faite : Font Bakery / OTS.
