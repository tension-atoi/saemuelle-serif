# Sæmuelle Serif

Deux polices à empattements dans l'esprit **Garamond**, **dessinées en code** avec une plume large simulée, tenue en biais. Licence **SIL OFL 1.1** (libre : utilisation, modification, redistribution).

- **Sæmuelle Serif Titre** : Garamond plein et contrasté, pour les titres et les logos.
- **Sæmuelle Serif Texte** : Garamond plus léger et plus ouvert, pour les paragraphes et les prix.

**Version actuelle : 2.010.** [Télécharger la dernière version](https://github.com/tension-atoi/saemuelle-serif/releases/latest) (zip : `.ttf` pour le bureau, `.woff2` pour le web, licence) · [Nouveautés de chaque version](CHANGELOG.md)

> À l'image de l'artisane qui l'a inspirée, cette police garde encore quelques caractères bruts. Le temps et les souvenirs sauront la polir.

![Affiche : la famille Sæmuelle Serif en une image](docs/affiche.png)

![les deux polices en situation](docs/duo.png)

| Titre | Texte |
|---|---|
| ![Titre](docs/specimen-titre.png) | ![Texte](docs/specimen-texte.png) |

<details>
<summary>Planches complètes : tous les caractères</summary>

![Planche complète, Titre](docs/planche-titre.png)

![Planche complète, Texte](docs/planche-texte.png)

</details>

## Utiliser

- Bureau : télécharger le zip de la [dernière version](https://github.com/tension-atoi/saemuelle-serif/releases/latest) (ou les `.ttf` de [`fonts/`](fonts/)), puis double-clic → « Installer ».
- Web :

```css
@font-face { font-family: "Sæmuelle Serif Titre"; src: url("fonts/SaemuelleSerifTitre-Regular.woff2") format("woff2"); font-display: swap; }
@font-face { font-family: "Sæmuelle Serif Texte"; src: url("fonts/SaemuelleSerifTexte-Regular.woff2") format("woff2"); font-display: swap; }
h1, h2 { font-family: "Sæmuelle Serif Titre", serif; }
body   { font-family: "Sæmuelle Serif Texte", serif; }
```

Chiffres alignés en colonne (prix, tableaux) : `font-variant-numeric: tabular-nums;` en CSS, ou « chiffres tabulaires » dans un logiciel de mise en page.

Ligatures `fi fl ff ffi ffl` et crénage inclus (tables `GSUB`/`GPOS`), actifs par défaut dans les navigateurs et logiciels de mise en page. Ligatures anciennes `ct st Th` en option (« ligatures conditionnelles », CSS `font-variant-ligatures: discretionary-ligatures`), pour un titre ou une carte. Classées serif dans le fichier (`OS/2` : « Oldstyle Serifs / Garalde », PANOSE empattements « Cove »). Contrôles passés à chaque version : les 18 contrôles de `outils/verifier.py`, OTS (filtre de Chrome/Firefox), Font Bakery `check-universal` (0 échec).

Couverture : **Latin-1 complet** et **Europe centrale** : français, anglais, espagnol, allemand, portugais, italien, néerlandais, langues scandinaves, islandais, polonais, tchèque, slovaque, hongrois, croate, slovène, roumain, turc. Plus `œ Œ`, guillemets et tirets typographiques, `€ … ‹ › ‚ „`, ligatures `fi fl ff ffi ffl` et `ct st Th` ; 291 glyphes par police. Pas encore : langues baltes, grec, cyrillique.

## Reconstruire

```bash
pip install fonttools brotli skia-pathops pillow
python3 source/construire.py                      # → fonts/ (les deux polices)
python3 outils/verifier.py fonts/SaemuelleSerifTitre-Regular.ttf
python3 outils/duo.py fonts docs/duo.png          # spécimen en situation
python3 outils/affiche.py fonts docs/affiche.png  # affiche : toute la famille en une image
python3 outils/planche.py fonts/SaemuelleSerifTitre-Regular.ttf docs/planche-titre.png "Titre"  # tous les caractères
```

Contrôles externes (facultatifs) : `pip install opentype-sanitizer fontbakery`, puis `python3 -m ots fonts/SaemuelleSerifTitre-Regular.ttf` et `fontbakery check-universal` sur chaque `.ttf` séparément (ensemble, Font Bakery les prend pour une seule famille et signale deux noms différents).

## Le nom

**Sæmuelle** s'écrit avec un **æ** : le *a* et le *e* soudés en une seule lettre (U+00E6), et la police dessine ce glyphe : le fût du *a* sert de flanc gauche au *e*. Le nom technique des fichiers reste en ASCII (`SaemuelleSerif…`), car les noms PostScript l'exigent. Pour taper æ : `Option + '` sur Mac (clavier US), `Alt + 145` sur Windows (pavé numérique), `Compose a e` sous Linux, selon la disposition du clavier.

Pour modifier le dessin : les **paramètres** (épaisseurs, contraste, empattements) sont dans `source/fontes.py`, les **lettres** dans `source/glyphes.py`.

## Contenu

| Chemin | Rôle |
|---|---|
| `source/fontes.py` | les deux jeux de paramètres : **le caractère de chaque police** |
| `source/glyphes.py` | une recette par glyphe, commune aux deux polices |
| `source/moteur.py` | la plume large : balayage, ellipses, découpes |
| `source/courbes.py` | contours fusionnés → courbes lisses (angles, droites, cubiques) |
| `source/crenage.py` | crénage optique mesuré sur les contours |
| `source/construire.py` | dessin → contours → fichiers TTF/WOFF2 |
| `fonts/` | polices compilées |
| `outils/` | inspection, vérification, spécimens, affiche, planches |
| `etude/` | Italiana (OFL) : police libre disséquée, avec sa licence |
| `essais/v1-facettes/` | premier essai (monoligne facettée), gardé pour l'historique ; la version Didot reste dans l'historique git |
| `docs/` | **la trace écrite**, et les images du README |
| `CHANGELOG.md` | les nouveautés de chaque version |

## La trace écrite

1. [Anatomie d'une police](docs/01-anatomie-d-une-police.md) : ce qu'est un `.ttf`, table par table, mesuré sur Italiana
2. [Fabrication](docs/02-fabrication.md) : la plume simulée, les deux polices, le journal des corrections, les limites
3. [Licences et droits](docs/03-licences-et-droits.md) : pourquoi OFL, les noms réservés, et ce qui reste à faire (vérification de marque)

## Licence

[SIL Open Font License 1.1](OFL.txt), avec les **noms réservés** « Sæmuelle » et « Saemuelle » : chacun peut utiliser, modifier et redistribuer ces polices, mais une version modifiée doit porter un autre nom. Le code de `source/` et `outils/` est publié sous la même licence tant qu'aucune licence logicielle distincte n'est choisie.

## Historique

Ce projet est né comme exercice dans un autre dépôt, puis en a été extrait avec son historique complet (`git subtree split`) : les commits remontent à la toute première exploration du format (étude d'Italiana) et au premier essai facetté.

© 2026 SP Joaillerie.
