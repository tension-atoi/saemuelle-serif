# Sæmuelle Serif

Deux polices à empattements dans l'esprit **Garamond**, **dessinées en code** avec une plume large simulée, tenue en biais. Licence **SIL OFL 1.1** (libre : utilisation, modification, redistribution).

- **Sæmuelle Serif Titre** : Garamond plein et contrasté, pour les titres et les logos.
- **Sæmuelle Serif Texte** : Garamond plus léger et plus ouvert, pour les paragraphes et les prix.

![les deux polices en situation](docs/duo.png)

| Titre | Texte |
|---|---|
| ![Titre](docs/specimen-titre.png) | ![Texte](docs/specimen-texte.png) |

## Utiliser

- Bureau : installer les `.ttf` de [`fonts/`](fonts/) (double-clic → « Installer »).
- Web :

```css
@font-face { font-family: "Sæmuelle Serif Titre"; src: url("fonts/SaemuelleSerifTitre-Regular.woff2") format("woff2"); font-display: swap; }
@font-face { font-family: "Sæmuelle Serif Texte"; src: url("fonts/SaemuelleSerifTexte-Regular.woff2") format("woff2"); font-display: swap; }
h1, h2 { font-family: "Sæmuelle Serif Titre", serif; }
body   { font-family: "Sæmuelle Serif Texte", serif; }
```

Ligatures `fi fl ff ffi ffl` et crénage inclus (tables `GSUB`/`GPOS`), actifs par défaut dans les navigateurs et logiciels de mise en page. Contrôles passés : OTS (filtre de Chrome/Firefox), Font Bakery `check-universal` (0 échec).

Couverture : Latin-1 complet (accents français, espagnols, allemands, portugais, scandinaves de base), `œ Œ æ Æ ß ø Ø`, chiffres, ponctuation et symboles courants (`@ % # + = * _ [ ] { } < > | ~ ^ ° × ÷ … « » ‘ “ ” ¡ ¿ & $ €`).

## Reconstruire

```bash
pip install fonttools brotli skia-pathops pillow
python3 source/construire.py                      # → fonts/ (les deux polices)
python3 outils/verifier.py fonts/SaemuelleSerifTitre-Regular.ttf
python3 outils/duo.py fonts docs/duo.png          # spécimen en situation
```

Contrôles externes (facultatifs) : `pip install opentype-sanitizer fontbakery`, puis `python3 -m ots fonts/SaemuelleSerifTitre-Regular.ttf` et `fontbakery check-universal fonts/*.ttf`.

## Le nom

**Sæmuelle** s'écrit avec un **æ** : le *a* et le *e* soudés en une seule lettre (U+00E6), et la police dessine ce glyphe : le fût du *a* sert de flanc gauche au *e*. Le nom technique des fichiers reste en ASCII (`SaemuelleSerif…`), car les noms PostScript l'exigent. Pour taper æ : `Option + '` sur Mac (clavier US), `Alt + 145` sur Windows (pavé numérique), `Compose a e` sous Linux, selon la disposition du clavier.

Pour modifier le dessin : les **paramètres** (épaisseurs, contraste, empattements) sont dans `source/fontes.py`, les **lettres** dans `source/glyphes.py`.

## Contenu

| Chemin | Rôle |
|---|---|
| `source/fontes.py` | les deux jeux de paramètres : **le caractère de chaque police** |
| `source/glyphes.py` | une recette par glyphe, commune aux deux polices |
| `source/moteur.py` | la plume large : balayage, ellipses, découpes |
| `source/crenage.py` | crénage optique mesuré sur les contours |
| `source/construire.py` | dessin → contours → fichiers TTF/WOFF2 |
| `fonts/` | polices compilées |
| `outils/` | inspection, vérification, spécimens |
| `etude/` | Italiana (OFL) : police libre disséquée, avec sa licence |
| `essais/v1-facettes/` | premier essai (monoligne facettée), gardé pour l'historique ; la version Didot reste dans l'historique git |
| `docs/` | **la trace écrite** |

## La trace écrite

1. [Anatomie d'une police](docs/01-anatomie-d-une-police.md) : ce qu'est un `.ttf`, table par table, mesuré sur Italiana
2. [Fabrication](docs/02-fabrication.md) : la plume simulée, les deux polices, le journal des corrections, les limites
3. [Licences et droits](docs/03-licences-et-droits.md) : pourquoi OFL, et la liste à régler avant publication

## Licence

[SIL Open Font License 1.1](OFL.txt), avec les **noms réservés** « Sæmuelle » et « Saemuelle » : chacun peut utiliser, modifier et redistribuer ces polices, mais une version modifiée doit porter un autre nom. Le code de `source/` et `outils/` est publié sous la même licence tant qu'aucune licence logicielle distincte n'est choisie.

## Sortir ce dossier vers son propre dépôt (avec son historique)

Ce projet est né dans un autre dépôt. Pour lui donner le sien : crée d'abord un dépôt **vide** sur GitHub (ex. `saemuelle-serif`), puis :

```bash
git clone --branch claude/relaxed-hawking-59bvbe https://github.com/tension-atoi/spjoaillerie-production.git extraction
```

```bash
cd extraction && git subtree split --prefix=police-libre -b saemuelle-serif
```

```bash
git push https://github.com/TON-COMPTE/saemuelle-serif.git saemuelle-serif:main
```

`git subtree split` réécrit l'historique pour ne garder que ce dossier, qui devient la racine du nouveau dépôt.
