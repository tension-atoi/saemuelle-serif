# Fil d'Or

Deux polices à empattements, **dessinées en code** avec une plume large simulée. Licence **SIL OFL 1.1** (libre : utilisation, modification, redistribution).

- **Fil d'Or Titre** : contraste extrême, esprit Didot, pour les titres et les logos.
- **Fil d'Or Texte** : plus légère et plus ouverte, pour les paragraphes et les prix.

![les deux polices en situation](docs/duo.png)

| Titre | Texte |
|---|---|
| ![Titre](docs/specimen-titre.png) | ![Texte](docs/specimen-texte.png) |

## Utiliser

- Bureau : installer les `.ttf` de [`fonts/`](fonts/) (double-clic → « Installer »).
- Web :

```css
@font-face { font-family: "Fil d'Or Titre"; src: url("fonts/FilDorTitre-Regular.woff2") format("woff2"); font-display: swap; }
@font-face { font-family: "Fil d'Or Texte"; src: url("fonts/FilDorTexte-Regular.woff2") format("woff2"); font-display: swap; }
h1, h2 { font-family: "Fil d'Or Titre", serif; }
body   { font-family: "Fil d'Or Texte", serif; }
```

Couverture : A–Z a–z 0–9, ponctuation courante, `& · $ € « » — –`, accents français, `œ Œ`.

## Reconstruire

```bash
pip install fonttools brotli skia-pathops pillow
python3 source/construire.py                      # → fonts/ (les deux polices)
python3 outils/verifier.py fonts/FilDorTitre-Regular.ttf
python3 outils/duo.py fonts docs/duo.png          # spécimen en situation
```

Pour modifier le dessin : les **paramètres** (épaisseurs, contraste, empattements) sont dans `source/fontes.py`, les **lettres** dans `source/glyphes.py`.

## Contenu

| Chemin | Rôle |
|---|---|
| `source/fontes.py` | les deux jeux de paramètres : **le caractère de chaque police** |
| `source/glyphes.py` | une recette par glyphe, commune aux deux polices |
| `source/moteur.py` | la plume large : balayage, ellipses, découpes |
| `source/construire.py` | dessin → contours → fichiers TTF/WOFF2 |
| `fonts/` | polices compilées |
| `outils/` | inspection, vérification, spécimens |
| `etude/` | Italiana (OFL) : police libre disséquée, avec sa licence |
| `essais/v1-facettes/` | premier essai (monoligne facettée), gardé pour l'historique |
| `docs/` | **la trace écrite** |

## La trace écrite

1. [Anatomie d'une police](docs/01-anatomie-d-une-police.md) : ce qu'est un `.ttf`, table par table, mesuré sur Italiana
2. [Fabrication de Fil d'Or](docs/02-fabrication-de-fil-d-or.md) : la plume simulée, les deux polices, le journal des corrections, les limites
3. [Licences et droits](docs/03-licences-et-droits.md) : pourquoi OFL, et la liste à régler avant publication

## Licence

[SIL Open Font License 1.1](OFL.txt). Le code de `source/` et `outils/` est publié sous la même licence tant qu'aucune licence logicielle distincte n'est choisie.

## Sortir ce dossier vers son propre dépôt (avec son historique)

Ce projet est né dans un autre dépôt. Pour lui donner le sien : crée d'abord un dépôt **vide** sur GitHub (ex. `fil-d-or`), puis :

```bash
git clone --branch claude/relaxed-hawking-59bvbe https://github.com/tension-atoi/spjoaillerie-production.git extraction
```

```bash
cd extraction && git subtree split --prefix=police-libre -b fil-d-or
```

```bash
git push https://github.com/TON-COMPTE/fil-d-or.git fil-d-or:main
```

`git subtree split` réécrit l'historique pour ne garder que ce dossier, qui devient la racine du nouveau dépôt.
