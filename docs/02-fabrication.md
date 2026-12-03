# 2. Fabrication de « Sæmuelle Serif » : deux polices, une seule recette

| | **Sæmuelle Serif Titre** | **Sæmuelle Serif Texte** |
|---|---|---|
| Usage | titres, logo, affiches | paragraphes, prix, interface |
| Esprit | Didot : contraste extrême, empattements filiformes | plus légère, plus ouverte, lisible en petit |
| Plein / délié (`w` / `t`) | 118 / 22 → **contraste ≈ 5** | 66 / 38 → **contraste ≈ 1,7** |
| Hauteur des minuscules | 455 | 500 (plus grande = plus lisible en petit) |
| Fichier | `SaemuelleSerifTitre-Regular.ttf` (21,7 Ko) · `.woff2` (8,5 Ko) | `SaemuelleSerifTexte-Regular.ttf` (23,2 Ko) · `.woff2` (9,3 Ko) |

Les deux s'inspirent du *Grimoire*, le système graphique de la bijouterie, qui associe Cormorant Garamond (titres fins) et EB Garamond (texte). **Aucun contour n'est tiré de ces polices** : elles n'ont servi que de direction d'ambiance.

![les deux polices en situation](duo.png)

## Le principe : une plume large, simulée

Un calligraphe qui écrit avec une plume plate obtient des pleins et des déliés **sans y penser** : la plume est large dans un sens et fine dans l'autre. On fait la même chose en code :

```
plume = ellipse de largeur w et de hauteur t
trait  = la plume balayée le long d'une ligne centrale (enveloppe convexe de la plume à chaque pas)
```

- Un trait **vertical** fait `w` d'épaisseur, un trait **horizontal** fait `t`, une courbe passe en douceur de l'un à l'autre.
- Un `O` est donc simplement une ellipse parcourue par la plume, et son contraste est automatique.
- Les **empattements** sont de fines barres horizontales (épaisseur `ts`) qui débordent du trait de `se`.
- Les **diagonales** (A, V, W, K, X…) sont des traits d'épaisseur fixe, l'une pleine, l'autre déliée, comme dans les Didot. Elles sont prolongées puis **coupées net** à la ligne de base.

Changer quelques nombres dans `source/fontes.py` change toute la police. C'est ainsi que Titre et Texte sortent de la **même recette** (`source/glyphes.py`).

## Chaîne de fabrication

```
source/fontes.py     ← 2 jeux de paramètres (Titre, Texte)
source/glyphes.py    ← 1 recette par glyphe : montants, panses, arcs, empattements, accents
source/moteur.py     ← la plume : balayage, enveloppes convexes, découpe, ellipses
        │
source/construire.py ← polygones → contours TrueType → fusion (skia-pathops)
        │               → accents composites, œ/Œ, .notdef → 10 tables → TTF + WOFF2
        ▼
fonts/SaemuelleSerifTitre-Regular.{ttf,woff2}   fonts/SaemuelleSerifTexte-Regular.{ttf,woff2}   (127 glyphes chacune)
```

## Ce que l'œil a corrigé (journal de mise au point)

Chaque défaut ci-dessous a été vu sur un rendu, puis corrigé dans le code. C'est la partie la plus instructive.

1. **Empattements invisibles.** Leur longueur était mesurée depuis le *centre* du trait. Avec un plein de 118, un empattement de 68 ne débordait que de 9 unités. Il est maintenant mesuré depuis le *bord* (`se`).
2. **Trous après `t` et `f`.** Les largeurs étaient fixées à la main. Elles sont maintenant **calculées sur le dessin réel** (boîte englobante + marges).
3. **Le `4` empiétait sur le `3`** : sa diagonale était prolongée au-delà du bord gauche.
4. **Le `y`** : le plein s'arrêtait à côté du délié. On calcule désormais le point exact où le délié croise la ligne de base, et le plein y aboutit.
5. **« ob jet », « f orme »** : le crochet du `j` et le chapeau du `f` comptaient dans la largeur. En typographie, ils **débordent** sur la lettre voisine. Les recettes déclarent maintenant leur `chasse` (la zone qui compte pour l'espacement).
6. **`&` et `·` manquants**, repérés seulement dans le spécimen « en situation ». D'où l'intérêt de tester un vrai texte, pas seulement l'alphabet.

7. **Le nom exigeait un glyphe.** « Sæmuelle » s'écrit avec un **æ** que la police n'avait pas : une police doit d'abord savoir écrire son propre nom. Le `æ` garde la panse et le fût du `a`, et le `e` vient se poser **sur ce fût partagé**. Le `Æ` fait monter la jambe fine du `A` jusqu'au fût du `E`.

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

- **Pas de ligatures** (table `GSUB`) : dans « fil », la boule du `f` frôle le point du `i`. Une ligature `fi` est la suite naturelle.
- **Pas de crénage** (table `GPOS`) : `AV`, `To`, `Ty`… restent un peu lâches.
- **Contours polygonaux** : les courbes sont faites de petits segments (tous les 6°), invisibles à l'usage mais pas « purs ». Une étape suivante serait d'en tirer de vraies courbes quadratiques.
- **Pas de hinting**, un seul style chacune (pas d'italique ni de gras).
- Couverture : A–Z a–z 0–9, ponctuation courante, `& · $ € « » — –`, accents français, `œ Œ æ Æ`. Manquent `@ % # + = * _ [ ] { }` et les autres langues.
- Validation faite : `outils/verifier.py` (10 contrôles), aller-retour `ttx`, rendu FreeType. Non faite : Font Bakery / OTS.
