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
- Ce projet : les contours de Fil d'Or sont **entièrement générés par le code de ce dépôt**. Aucun point n'est tiré d'Italiana ni d'une police commerciale. Italiana n'est dans `etude/` que comme objet d'étude, avec sa licence d'origine.
- **S'inspirer n'est pas copier.** Fil d'Or Titre/Texte vont *dans la direction* du Grimoire de la bijouterie (Cormorant Garamond, EB Garamond, elles-mêmes sous OFL) : contraste, empattements fins, élégance. Un style, un genre (« Didot », « Garamond ») n'appartient à personne. Ce qui est protégé, ce sont des contours précis, et aucun n'a été repris.

## Ce qu'il faut régler avant de publier

- [ ] Sortir le dossier `police-libre/` du dépôt de la bijouterie vers un dépôt dédié (voir le README pour la commande).
- [ ] Remplacer « Les auteurs de Fil d'Or » (`OFL.txt` et `COPYRIGHT` dans `source/construire.py`) par le vrai titulaire du droit d'auteur.
- [ ] Vérifier que les noms « Fil d'Or », « Fil d'Or Titre », « Fil d'Or Texte » ne heurtent pas une marque (recherche de marques CA/EU/US).
- [ ] Décider si un **nom réservé** est voulu. Ici : non (aucun RFN déclaré), donc des forks peuvent garder le nom.
- [ ] Conserver `etude/Italiana-OFL.txt` à côté d'`Italiana-Regular.ttf` (obligation OFL de redistribuer la licence).
