# 2. Fabrication de « Sæmuelle Serif » : deux polices, une seule recette

| | **Sæmuelle Serif Titre** | **Sæmuelle Serif Texte** |
|---|---|---|
| Usage | titres, logo, affiches | paragraphes, prix, interface |
| Esprit | Garamond (Garalde) plein, pour les grands corps | Garamond plus léger et plus ouvert, lisible en petit |
| Plein (`w`) · délié le plus fin (`2×nb`) | 100 · 22 | 70 · 30 |
| Axe (inclinaison de la plume `ang`) | 22° | 22° |
| Capitales / minuscules / ascendantes | 650 / 405 / 720 | 650 / 425 / 720 |
| Fichier | `SaemuelleSerifTitre-Regular.ttf` (61,4 Ko) · `.woff2` (17,8 Ko) | `SaemuelleSerifTexte-Regular.ttf` (63,9 Ko) · `.woff2` (18,4 Ko) |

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
source/crenage.py    ← mesure l'espace perçu entre chaque paire (lettres, chiffres, ponctuation) → valeurs de crénage
source/construire.py ← polygones → contours TrueType → fusion (skia-pathops)
        │               → accents composites, œ/Œ, .notdef → 10 tables → TTF + WOFF2
        ▼
fonts/SaemuelleSerifTitre-Regular.{ttf,woff2}   fonts/SaemuelleSerifTexte-Regular.{ttf,woff2}   (189 glyphes chacune, avec GSUB + GPOS + GDEF)
```

## Ce que l'œil a corrigé (journal de mise au point)

Chaque défaut ci-dessous a été vu sur un rendu, puis corrigé dans le code. C'est la partie la plus instructive. (1 à 7 : version Didot, toujours valables ; 8 à 11 : passage au Garamond ; 12 à 15 : reprises de G, K, k, R, 5 et des accents ; 16 à 21 : dernière passe.)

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

## Dernière passe avant publication

16. **`G` et `J`/`j` : encoches.** À la jonction arc / fût, le fût s'arrêtait à plat au bord de la courbe. Il descend maintenant de 10-18 unités *dans* la courbe, dont le bord extérieur est calé exactement sur le sien (`cj = xj - rxh + (w/2 - ex)`). Le congé sous la barre du `G` a disparu : il faisait un crochet parasite.
17. **Symboles et Latin-1.** 40 glyphes de plus, sans lettre redessinée : les accents `tilde` et `ring` sont nouveaux, tout le reste est de la **composition** (`á ã å ñ õ ý`…, tableau `_LATIN` de `construire.py`). `ß`, `ø/Ø`, `@ % #`, accolades, guillemets bas et hauts sont dessinés. `¡ ¿` sont `! ?` retournés. Les signes `+ = < > × ÷` partagent la même chasse, centrés, sinon Font Bakery s'en plaint (et un `=` décalé se voit dans une formule).
18. **Crénage étendu.** Pour la ponctuation, comparer des silhouettes entières ne marche pas : une virgule n'occupe que ses lignes du bas. On ne mesure donc que **les lignes où le signe a de l'encre**, contre le même signe posé près d'un `H` (ou d'un `n`) : `T.` et `V,` se resserrent (la virgule est sous le bras du `T`), `H.` ne bouge pas. Les chiffres se crénent comme des capitales. Au total environ 4 200 paires de base.
19. **De vraies courbes.** Les contours étaient des polygones à pas de 6°. La fonction `lisser()` reclasse chaque sommet : **coin** si le virage dépasse 26° ou si un segment voisin est long (> 50 : bords droits, empattements), **point de contrôle** sinon. TrueType place alors lui-même le point de la courbe au milieu de chaque paire de points de contrôle : c'est une B-spline quadratique, sans ajouter un seul point. Rendu vérifié sur `S æ Q g é & @` : plus aucune facette ; les coins restent francs.
20. **Ce que disent OTS et Font Bakery**, corrigé : OS/2 en version 4, `fsSelection` (Regular + USE_TYPO_METRICS), `ulCodePageRange1` (Latin 1), `head.fontRevision` aligné sur la version du nom, noms Mac supprimés (platform 1, inutiles), tables `gasp` et `prep`, table `GDEF` avec classes de glyphes et **positions du curseur dans les ligatures** (cliquer au milieu d'un `ffi` place le curseur entre `f` et `f`, pas devant ou derrière).
21. **`ß` et `@` repris.** Le `ß` était étroit et son ventre du haut bouché par l'épaisseur de la plume : les deux ventres sont maintenant dimensionnés par leur largeur *extérieure* (le haut plus petit que le bas, comme il se doit), et la goutte du bas s'écarte du fût. Le petit « a » du `@` est tracé à la plume de la police (au lieu d'un trait fin), avec une vraie tige, et sa queue rejoint le grand cercle.
22. **Déclarée serif dans le fichier (v2.001).** Le dessin avait des empattements, mais la table `OS/2` ne le disait pas : `sFamilyClass` et PANOSE étaient à 0 (« non précisé »), et Word, les outils de substitution ou les filtres « Serif » des catalogues ne pouvaient pas la ranger. Maintenant : `sFamilyClass = 0x0102` (classe 1 « Oldstyle Serifs », sous-classe 2 « Garalde ») ; PANOSE : texte latin, empattements **Cove** (raccordés par un congé), proportions Old Style, et une graisse mesurée sur le rapport hauteur des capitales / épaisseur du fût (Titre 6,5 → « Medium », Texte 9,3 → « Book »). Les autres champs PANOSE restent à « Any » : on ne déclare que ce qu'on mesure. Le dessin ne change pas.
23. **Les défauts visibles en grand corrigés (v2.002).** Vue à 400 px et plus, la police montrait des facettes, des bosses aux raccords des arches et des terminaisons pincées. Corrections :
    - **Ajustement de courbes** (`source/courbes.py`, nouveau) : après la fusion des traits, chaque contour est découpé à ses vrais angles ; les longs segments droits (fûts, barres) restent des droites, avec tangente imposée aux courbes voisines ; le reste est lissé (Taubin) puis ajusté par des cubiques (Schneider), converties en quadratiques TrueType. Le `Q` passe de 640 à 76 points, sans facette.
    - Plume et arcs échantillonnés plus finement dans le moteur.
    - **Arches `m n h r` et `u`** : l'arc s'arrête à l'horizontale puis descend droit, plus de bosse au raccord du fût. Mêmes reprises pour le crochet du `a`, l'œil du `e`, la queue du `t`, le `y`, les becs de `C G`, le `5`.
    - **Gouttes** : enveloppe convexe de la bille et de la plume en fin de trait, au lieu d'un rond posé sur une tige.
    - **Épine de `S s $`** : spline naturelle par sept points clés, courbure continue.
    - **`ß`, `&`, `Æ` redessinés** : `ß` en deux ventres liés par une spline, `&` à bras continu terminé par une goutte, `Æ` dont la diagonale rejoint proprement la barre du haut.
24. **Audit des caractères encore bruts (v2.003).** Revue de tout le jeu en très grand corps ; repris :
    - **`G`** : le fût droit naît au bout de l'arc, son bord droit affleure la courbe ; ce qui reste dessous forme l'éperon (plus de cran à la barre).
    - **`J` `j`** : la courbe part verticale à l'intérieur du fût (plus d'angle au raccord).
    - **`6` `9`** : un seul trait, du grand arc du haut (qui finit vertical) jusque dans la panse, verticale au même point : plus d'encoches sur le flanc.
    - **`@`** : tige et queue du petit « a » d'un seul trait de plume (spline) qui rejoint le grand cercle, tête coupée net.
    - **`g`** : oreille en drapeau délié terminé par une goutte, au lieu d'un rectangle.
    - **`« » ‹ ›`** : chevrons dessinés comme un polygone net (branche du haut déliée, du bas pleine, bouts coupés à l'horizontale).
    - **Gouttes** (`a c f r y 2 3 5 ? & ß J j 6`) : la goutte s'enveloppe avec quelques positions de la plume le long de la fin du trait (`le_long()`) : plus de creux entre la bille et la courbe.
25. **Seconde passe : `a`, `3`, `U`, et les gouttes (v2.004).**
    - **Vraies gouttes** (`goutte_arc()`) pour `a c f r 2 3 5 ?` : le trait s'arrête 14° avant la fin, puis des plumes de plus en plus petites, enveloppées avec la bille, l'amincissent jusqu'à elle. La bille est ronde, posée dans le prolongement du trait ; fini le bec de plume qui dépassait.
    - **`3`** : la panse du bas repart sous la langue du milieu, la jonction est pleine.
    - **`U`** : vrai pied à congé sous le fût droit (au lieu d'un petit éperon), raccord du fût gauche sans marche.
    - **Cédille** : un seul trait (spline) qui descend, s'enroule et finit en goutte, au lieu de trois morceaux de plume ronde.
26. **Troisième passe (v2.005).**
    - **`g`** : les deux boucles n'étaient pas reliées (le lien s'arrêtait avant la panse du haut). Le lien est maintenant une spline tangente aux deux boucles ; l'oreille finit en goutte effilée.
    - **`5`** : le fût n'est plus un trait droit et raide : il penche (son haut part vers la droite), légèrement galbé, et forme un seul trait de plume avec la panse ; bec au bout de la barre.
    - **`S` `s`** : petits becs verticaux aux deux bouts, comme au `C`, au lieu de bouts de plume coupés en biais.
    - **`y`** et **`&`** : queue et bras finis en goutte effilée (`trait_goutte()`, l'équivalent de `goutte_arc()` pour un trait libre).
    - **`6` `9`** : goutte du haut effilée.
27. **Quatrième passe (v2.006).**
    - **`&`** : le bras finit en bec vertical (comme au `C`) et le pied part en goutte effilée, au lieu de bouts de plume coupés.
    - **`C`** : un petit bec aussi au bout de la courbe du bas, pour répondre à celui du haut.
    - **`3`** : la langue du milieu n'est plus un morceau rapporté : l'arc du haut se prolonge vers la gauche et s'amincit en petite goutte ; la panse du bas part dessous, coupée net (plus de creux ni de lèvre).
28. **Planche complète et nouveaux signes (v2.007).**
    - **Nouveaux** : `© ® £ § ±`. Les lettres du © et du ® sont tracées avec une plume réduite (même angle) dans un cercle fin ; le `£` a un crochet à goutte comme le `f` ; le `§` est une boucle fermée prise entre deux demi-S.
    - **`fi` `fl`** dessinées d'un tenant (`glyphes.py`) au lieu d'être collées : dans `fi` la barre du f file jusqu'au i ; dans `fl` le crochet du f passe au-dessus et devient le haut du l. `ffi` et `ffl` posent un f devant.
    - **`'` `"`** : des larmes (tête ronde, pointe fine) au lieu de coins plats. **`*`** : cinq pétales en larme. **`^`** : dessiné comme l'accent du ê (jambe déliée, jambe pleine).
    - **`W`** : pleins allégés (il paraissait penché). **`Q`** : queue raccourcie.
29. **Latin-1 complet et ligatures f d'un tenant (v2.008).**
    - **Toutes les ligatures f** (`fi fl ff ffi ffl`) sont dessinées dans `glyphes.py` ; `construire.py` n'assemble plus rien. Quand un f est suivi d'un fût (`ff`, `fl`), son crochet devient une **arche**, la même que celle du `n` : à 0° le trait est vertical et a l'épaisseur du fût, d'où un raccord sans cran (avant, la goutte du premier f heurtait le second, et le `fl` gardait un petit cran en Texte).
    - **`£`** : la base part d'une goutte à gauche et ondule jusqu'à la droite.
    - **Latin-1 complet** : `¢ ¤ ¥ ¦ ª ¬ ¯ µ ¶ ¹ ² ³ º ¼ ½ ¾ Ð ð Þ þ`. Le trait d'union conditionnel (U+00AD) reste volontairement absent : invisible, il est géré par les logiciels eux-mêmes, et Font Bakery déconseille de le dessiner. Exposants, ordinaux et fractions réutilisent les chiffres et les lettres à l'échelle (`reprendre()`) ; `¢ ¥ µ Ð` partent de `c Y u D` ; `Þ þ ð ¶ ¤` sont dessinés.
30. **Europe centrale, chiffres tabulaires, `ð` refait (v2.009).**
    - **Six accents nouveaux** : caron `ˇ`, brève `˘`, point `˙`, double aigu `˝`, ogonek `˛` (crochet plein en haut, effilé en bas) et virgule souscrite. Le caron de `ď ť ľ Ľ` est une petite virgule posée à droite du fût, comme le veut l'usage tchèque et slovaque.
    - **57 lettres** pour le polonais, le tchèque, le slovaque, le hongrois, le croate, le slovène, le roumain et le turc : presque toutes par composition (`construire.py`, table `_EC`) ; `Ł ł Đ đ` sont dessinées (barre oblique ou barre sur la hampe). Les composées héritent du crénage de leur lettre de base.
    - **Chiffres tabulaires** (`tnum`) : `zero.tnum` à `nine.tnum`, même chasse pour les dix (celle du plus large), dessin centré. Pour aligner des prix en colonne : `font-variant-numeric: tabular-nums`.
    - **`ð`** : la crosse est maintenant un arc d'ellipse qui part à 0°, au même point et avec la même tangente que le flanc de la panse : plus de bosse au raccord. Elle finit en goutte, comme le haut du `c`.
31. **Ligatures anciennes `ct`, `st`, `Th` (v2.010).**
    - Rangées dans la fonction **`dlig`** (ligatures conditionnelles), **désactivées par défaut** : elles ne s'appliquent que si on les demande (`font-variant-ligatures: discretionary-ligatures` en CSS, ou l'option « ligatures conditionnelles » d'InDesign). Le texte reste `c t`, `s t`, `T h` : la copie, la recherche et l'orthographe ne changent pas.
    - **`ct` et `st`** : le haut du `c` (ou l'épaule du `s`) perd sa goutte ; un délié, tracé à la plume ronde fine, part du coin droit de la plume, monte en une large arche jusque près des ascendantes et redescend à la verticale dans le fût du `t` (fonction `delie_haut`). Le `t` s'écarte un peu pour laisser l'arche respirer.
    - **`Th`** : la barre du `T` file jusqu'au fût du `h`, qui devient son appui ; le fût droit du `T` reste centré.
    - Crénage : les trois ligatures prennent le crénage de leur dernière lettre (`t`, `h`) ; curseur placé entre les deux lettres (`GDEF`).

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

- **Crénage optique, pas manuel** : aucune paire n'a été corrigée à la main ; des cas particuliers (`Th`, `Ty` en italique, chiffres proportionnels) mériteraient un coup d'œil humain.
- **Chiffres** : proportionnels par défaut (un `1` est plus étroit) ; tabulaires avec la fonction `tnum`.
- **Ligatures** : `fi fl ff ffi ffl` (actives par défaut) et `ct st Th` (conditionnelles, `dlig`). Pas d'autres ligatures anciennes (`sp`, `ſt`, `Qu`…).
- **Un seul style** chacune : pas d'italique ni de gras.
- Couverture : **Latin-1 complet** (sauf le trait d'union conditionnel, invisible) et les lettres du **polonais, tchèque, slovaque, hongrois, croate, slovène, roumain et turc** ; plus `œ Œ ı`, guillemets et tirets typographiques, `… € ‹ › ‚ „`, ligatures f et `ct st Th`. Manquent : baltes (letton, lituanien), maltais, grec, cyrillique, flèches.
- Validation faite : `outils/verifier.py` (18 contrôles), aller-retour `ttx`, rendu FreeType/HarfBuzz, **OTS** (le filtre de Chrome et Firefox) : passe ; **Font Bakery** (`check-universal`, police par police) : 0 échec ; au plus 1 avertissement (nombre de contours de certains glyphes, attendu pour un dessin fait de traits de plume fusionnés).
- **Pas de hinting** : on déclare la table `gasp` (lissage à toutes les tailles) et un `prep` minimal (« smart dropout »), ce qui suffit sur écrans modernes ; l'affichage en très petite taille sous Windows n'est pas optimisé.
