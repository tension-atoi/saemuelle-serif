# Versions

Chaque version est publiée comme *release* GitHub (zip : `.ttf`, `.woff2`, `OFL.txt`, `README.md`). Le détail de chaque correction, avec le pourquoi, est dans le [journal de fabrication](docs/02-fabrication.md).

## 2.010
- **Ligatures anciennes `ct`, `st`, `Th`**, conditionnelles (`dlig`) : désactivées par défaut, à demander avec `font-variant-ligatures: discretionary-ligatures`. Le `c` ou le `s` lance un délié en arche qui retombe dans le `t` ; la barre du `T` file jusqu'au `h`.

## 2.009
- **Europe centrale** : polonais, tchèque, slovaque, hongrois, croate, slovène, roumain, turc (57 lettres, six accents nouveaux : `ˇ ˘ ˙ ˝ ˛` et virgule souscrite).
- **Chiffres tabulaires** (`tnum`) : tous de même chasse, pour aligner des prix en colonne.
- **`ð`** redessiné : crosse en arc qui naît dans le flanc de la panse, finie en goutte.

## 2.008
- **Latin-1 complet** : `¢ ¤ ¥ ¦ ª ¬ ¯ µ ¶ ¹ ² ³ º ¼ ½ ¾ Ð ð Þ þ` (214 glyphes).
- **Ligatures `ff ffi ffl`** dessinées d'un tenant : le crochet du premier f devient une arche qui descend dans le fût suivant (plus de goutte qui heurte le second f).
- **`fl`** : plus de cran au raccord en Texte. **`£`** : base refaite, partant d'une goutte.

## 2.007
- **Nouveaux signes** : `© ® £ § ±`.
- **Ligatures `fi` et `fl`** dessinées d'un seul tenant (la barre du f file jusqu'au i ; le crochet du f devient le haut du l).
- **Guillemets droits `'` `"`** en larmes, **astérisque** à cinq pétales, **`^`** dessiné comme l'accent du ê.
- **`W`** allégé (il paraissait penché), queue du **`Q`** raccourcie.
- Fichiers : adresses du fabricant et du dépôt (table `name` n° 11 et 12), description propre à chaque police.

## 2.006
- **`&`** : bras fini en bec vertical, pied en goutte effilée.
- **`C`** : petit bec au bout de la courbe du bas.
- **`3`** : la langue du milieu prolonge l'arc du haut et finit en goutte ; plus de creux ni de lèvre.

## 2.005
- **`g`** : les deux boucles sont enfin reliées. **`5`** : fût penché et galbé, d'un seul trait avec la panse.
- **`S s`** : becs verticaux. Gouttes effilées sur **`y`**, **`&`**, **`6 9`**.

## 2.004
- Vraies gouttes effilées (`a c f r 2 3 5 ?`). **`3`** et **`U`** repris ; **cédille** d'un seul trait.

## 2.003
- Audit en très grand corps : **`G J j 6 9 @ g`**, guillemets `« » ‹ ›`, gouttes fondues dans le trait.

## 2.002
- **Courbes lisses** (ajustement de courbes sur les contours fusionnés), arches `m n h r u` sans bosse, gouttes refaites ; **`ß & Æ`** redessinés.

## 2.001
- Déclarée **serif** dans le fichier (`OS/2` : Oldstyle Serifs / Garalde, PANOSE « Cove »).

## 2.000
- Première version à la plume large simulée, direction Garamond (axe oblique, congés, becs, gouttes) : deux polices, Titre et Texte. Titulaire SP Joaillerie, noms réservés « Sæmuelle » et « Saemuelle ».
