# Motrice d’extrémité MR3V / MR6V : modèle extérieur détaillé

Fichier : `MR_motrice_extremite.blend`. Les rames complètes sont dans `MR3V_exterieur.blend` et `MR6V_exterieur.blend` ([fiche](modeles_mr_intermediaires.md)).

![Trois quarts](../../maquettes/rendus/MR_extremite_trois_quarts.webp)

**État au 27 décembre 2026.** L’extérieur est modélisé et contrôlé dans Blender. Il est exporté dans la [révision 4 du mod d’essai](../mod/fiche_essai.md), validée en jeu le même jour, sauf les voyageurs.

## Ce qui est mesuré et ce qui ne l’est pas

| Partie | Statut | Base |
|---|---|---|
| Nez, anneau lumineux, pare-brise, joint de cabine | Mesuré | Cinq photos calées ensemble : P005, P006, P008, P009, P010 |
| Carénages et anti-chevauchement | Mesuré | P009, P010 |
| Portes, baies, joints de jupe | Mesuré | P008, P005 ; cotes de `geometrie.py` |
| Climatisation, coffre avant, antennes | Position mesurée, dessus estimé | P005, P008 |
| Bogie et dessous, côté droit | Mesuré, profondeur estimée | Rame voisine sur P010 |
| Dessous, côté gauche | Mesuré, profondeur estimée | P007, P005 |
| Attelage | Face mesurée, longueur et arrière estimés | P009, P010 |
| Livrée | Relevée sur la rame 111 | Varie de quelques centimètres d’une rame à l’autre |
| Dessus du toit, équipement arrière de toiture | Estimé | Aucune vue de dessus |
| Pantographe replié, détails | Estimé | Vu levé seulement |
| Hauteur libre des portes (2,00 m), embrasures | Estimé | Largeur de 1,65 m officielle |
| Raccord avec la voiture suivante | Mesuré à l’extérieur | P005, P007, P008 ([fiche](modeles_mr_intermediaires.md)) |
| Intérieur | Voir [INTERIEURS_MR.md](interieurs_mr.md) | P001 à P004, V005 |
| MR3V | **Transposé** | Même voiture que la MR6V, faute de photos propres |

Logos, marque du constructeur et numéro de rame sont absents : leur usage demande un accord.

## Contrôles

| Contrôle | Résultat |
|---|---|
| Écart de forme aux relevés, 624 points | 6 mm en moyenne, 21 mm pour 95 % des points, 66 mm au pire |
| Limite bleu et blanc, 65 points | 11 mm en moyenne, 60 mm au pire |
| Hauteur, largeur | 3,99 m et 2,80 m |
| Triangles | 65 125, variantes comprises (deux pantographes, trois anneaux) |
| Faces à l’envers visibles de l’extérieur | 1,2 pour mille des rayons, surtout l’ancien intérieur provisoire et les bords de vitres (mesure faite avant l’intérieur détaillé) |

Tolérance retenue, fixée pour ce travail : 10 mm en moyenne, 25 mm pour 95 % des points. L’ensemble la respecte. **Huit séries prises seules la dépassent**, sur P005, P006 et P008 : photos plus lointaines, contour noyé dans la lueur des feux. P009 et P010, les plus nettes, sont dedans hors livrée.

Les photos de contrôle ont servi à la mesure. Ce résultat prouve que le maillage suit les relevés, pas que les relevés sont exacts.

Détail : `controle/controle_MR_extremite.json`. Superpositions : [P005](../../controle/superposition_MR_extremite_P005.webp), [P006](../../controle/superposition_MR_extremite_P006.webp), [P008](../../controle/superposition_MR_extremite_P008.webp), [P009](../../controle/superposition_MR_extremite_P009.webp), [P010](../../controle/superposition_MR_extremite_P010.webp).

## Refaire le modèle

Depuis `outils/mod`, avec Blender 5.3 :

1. `blender --background --python modele_mr_extremite.py` écrit le `.blend`.
2. `blender --background ../../maquettes/MR_motrice_extremite.blend --python verif_mr_extremite.py` contrôle forme et cotes.
3. Même commande avec `faces_envers.py` : faces que le jeu n’afficherait pas.
4. Même commande avec `rendu_mr_extremite.py -- SORTIE trois_quarts,bogie 1920 64` : images.

Corriger les scripts, jamais le `.blend` : il est réécrit à chaque fois. La mesure du nez est expliquée dans `scripts/mesure_nez/LISEZMOI.md`.

## À faire avant le jeu

- Ramener les pivots de portes, bogies et essieux à ceux du mod d’essai.
- Créer les niveaux de détail et alléger bogies et dessous.
- Remplacer les couleurs unies par des matières avec textures.
