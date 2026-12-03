# 3. Licences et droits (notes de travail, pas un avis juridique)

## Pourquoi on a travaillé sur une police OFL

La **SIL Open Font License 1.1** autorise explicitement : utiliser, **étudier**, modifier et redistribuer la police (même en l'intégrant à un produit commercial), à condition de :

- garder la licence et le copyright avec la police ;
- **ne pas vendre la police seule** ;
- distribuer les dérivés sous la même OFL ;
- ne pas réutiliser un **nom réservé** (RFN) pour un dérivé, si l'auteur en a déclaré un (Italiana : « Italiana »).

Disséquer Italiana est donc légitime. Cela apprend le format, pas à contourner une licence.

## Format ≠ dessin

- Le **format de fichier** (SFNT/TrueType/OpenType) est une norme publique, documentée (Microsoft, Apple, ISO/IEC 14496-22). Écrire un fichier de police est libre.
- Le **logiciel de police** (les contours + tables) est protégé par le droit d'auteur du dessinateur. Les contours *copiés* d'une police sous licence restrictive (même retracés ou « presque identiques ») sont un risque réel.
- Le **nom** de la police peut être une marque.
- Ce projet : les contours de Sæmuelle Serif sont **entièrement générés par le code de ce dépôt**. Aucun point n'est tiré d'Italiana ni d'une police commerciale. Italiana n'est dans `etude/` que comme objet d'étude, avec sa licence d'origine.
- **S'inspirer n'est pas copier.** Sæmuelle Serif Titre/Texte vont *dans la direction* du Grimoire de la bijouterie (Cormorant Garamond, EB Garamond, elles-mêmes sous OFL) et du genre Garamond en général : axe oblique, congés, becs, gouttes. Le Garamond est un style du XVIᵉ siècle ; aucun contour d'une numérisation existante n'a été utilisé. Un style, un genre (« Didot », « Garamond ») n'appartient à personne. Ce qui est protégé, ce sont des contours précis, et aucun n'a été repris.

## Le nom réservé (Reserved Font Name)

La police porte le nom de la marque. L'OFL permet à quiconque de la modifier et de la redistribuer. **Sans précaution**, quelqu'un pourrait diffuser une « Sæmuelle Serif » altérée.

D'où la clause de **nom réservé**, inscrite dans `OFL.txt` et dans le copyright de chaque fichier :
`Copyright 2026 SP Joaillerie, with Reserved Font Names "Sæmuelle" and "Saemuelle".`

- **Utiliser** la police telle quelle, même dans un produit commercial : permis, sous son nom.
- **La modifier et la redistribuer** : permis, mais **sous un autre nom** (condition 3 de l'OFL).
- Ce n'est pas une marque déposée : cela protège le nom *dans le cadre de cette licence*. Pour une protection générale du nom, il faut un dépôt de marque.

## Ce qu'il faut régler avant de publier

- [x] Sortir le projet du dépôt de la bijouterie vers un dépôt dédié, avec son historique (`git subtree split`) : [tension-atoi/saemuelle-serif](https://github.com/tension-atoi/saemuelle-serif), public.
- [x] Publier des versions téléchargeables : une *release* GitHub par version (zip : `.ttf`, `.woff2`, `OFL.txt`, `README.md`).
- [x] Adresses dans les fichiers : table `name` n° 11 (site du fabricant, spjoaillerie.com) et n° 12 (page du dessin : ce dépôt).
- [x] Titulaire du droit d'auteur : **SP Joaillerie** (`OFL.txt`, `COPYRIGHT` dans `source/construire.py`, table `name` n° 0, 8 et 9). Le nom commercial peut être remplacé par la raison sociale exacte : modifier ces deux endroits et reconstruire.
- [ ] Vérifier que « Sæmuelle » / « Saemuelle » ne heurte pas une marque déjà déposée, au minimum dans la classe 9 (logiciels, polices) : base de données des marques de l'**OPIC** (Canada), **eSearch plus** de l'EUIPO, **Trademark Search** de l'USPTO. Ce n'est pas un avis juridique.
- [x] **Noms réservés déclarés** : « Sæmuelle » et « Saemuelle » (les deux graphies, pour éviter un contournement par l'orthographe ASCII).
- [x] Conserver `etude/Italiana-OFL.txt` à côté d'`Italiana-Regular.ttf` (obligation OFL de redistribuer la licence).
