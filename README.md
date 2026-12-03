# Fil d'Or

Police **monoligne à extrémités facettées**, dessinée en code. Licence **SIL OFL 1.1** (libre : utilisation, modification, redistribution).

![spécimen](docs/specimen.png)

## Utiliser

- Bureau : installer [`fonts/FilDor-Regular.ttf`](fonts/FilDor-Regular.ttf) (double-clic → « Installer »).
- Web : [`fonts/FilDor-Regular.woff2`](fonts/FilDor-Regular.woff2)

```css
@font-face { font-family: "Fil d'Or"; src: url("fonts/FilDor-Regular.woff2") format("woff2"); font-display: swap; }
h1 { font-family: "Fil d'Or", sans-serif; }
```

Couverture : A–Z a–z 0–9, ponctuation courante, `$ €`, `« » — –`, accents français, `œ Œ`.

## Reconstruire

```bash
pip install fonttools brotli skia-pathops pillow
python3 source/construire.py                                  # → fonts/
python3 outils/verifier.py fonts/FilDor-Regular.ttf           # contrôles
python3 outils/specimen.py fonts/FilDor-Regular.ttf docs/specimen.png
```

## Contenu du dépôt

| Chemin | Rôle |
|---|---|
| `source/dessins.py` | les lettres (polylignes) : **c'est ici qu'on dessine** |
| `source/construire.py` | trait → contours → fichier de police |
| `fonts/` | polices compilées (TTF, WOFF2) |
| `outils/` | inspection, vérification, spécimen |
| `etude/` | Italiana (OFL) : police libre disséquée, avec sa licence |
| `docs/` | **la trace écrite** : anatomie du format, fabrication, licences |

## La trace écrite

1. [Anatomie d'une police](docs/01-anatomie-d-une-police.md) : ce qu'est un `.ttf`, table par table, mesuré sur Italiana
2. [Fabrication de Fil d'Or](docs/02-fabrication-de-fil-d-or.md) : la chaîne, les pièges, les limites
3. [Licences et droits](docs/03-licences-et-droits.md) : pourquoi OFL, et la liste à régler avant publication

## Licence

[SIL Open Font License 1.1](OFL.txt). Le code de `source/` et `outils/` est publié sous la même licence tant qu'aucune licence logicielle distincte n'est choisie.
