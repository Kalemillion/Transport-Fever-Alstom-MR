# Remorque, motrice intermédiaire et rames MR complètes

![MR6V](../../maquettes/rendus/MR6V_exterieur_trois_quarts.webp)

**État au 27 décembre 2026.** Les extérieurs de la MR3V et de la MR6V sont complets dans Blender. Ils sont exportés dans la [révision 4 du mod d’essai](../mod/fiche_essai.md), validée en jeu le même jour, sauf les voyageurs. Les [intérieurs](interieurs_mr.md) sont faits aussi, et attendent leur essai en jeu avec la révision 5.

| Fichier | Contenu |
|---|---|
| `MR_remorque.blend` | Voitures R : une par MR3V, deux par MR6V |
| `MR_motrice_intermediaire.blend` | Voitures 3 et 4 de la MR6V |
| `MR_raccord.blend` | Raccord entre deux voitures : cadre à crochets, soufflet, couvre-joint |
| `MR3V_exterieur.blend`, `MR6V_exterieur.blend` | Rames assemblées, avec la [motrice d’extrémité](modele_mr_extremite.md) |

La MR3V est une MR6V raccourcie : mêmes voitures, sans les deux motrices intermédiaires. Les deux rames partagent donc les mêmes modèles.

## Repère

X va vers la motrice d’extrémité de la même demi-rame. Une voiture de la seconde moitié est tournée de 180°, sans échelle négative.

## Pantographes : erreur du dossier corrigée

P005 et P007 montrent un bras sur les voitures 1, 3, 4 et 6. Sur les voitures 3 et 4, il est **à l’about tourné vers la remorque**. Le dossier le plaçait à l’autre bout. `geometrie.py`, les plans et les maquettes sont corrigés. La révision 3 du mod d’essai les a au bon bout ; la révision 2 garde l’ancienne position.

## Ce qui est mesuré et ce qui ne l’est pas

| Partie | Statut | Base |
|---|---|---|
| Caisse, portes, baies des deux voitures | Mesuré | Mêmes cotes que la motrice d’extrémité, recoupées sur la voiture 2 |
| Raccord entre voitures 1 et 2, côté extérieur | Mesuré | P005, P007, P008 |
| Tôles inclinées sous les abouts | Mesuré à gauche, symétrie supposée | P005, P007 |
| Toiture de la remorque : climatisation, deux coffres, capots | Position mesurée, dessus estimé | P005, P008 |
| Remorque, dessous côté gauche | Mesuré, profondeur estimée | P005, P007 |
| Motrice intermédiaire, dessous côté gauche | Position à quelques décimètres | P005, voiture 3 à plus de 35 m |
| Motrice intermédiaire, climatisation et pantographe | Position à quelques décimètres | P005 |
| Motrice intermédiaire, autres équipements de toiture | **Estimé**, à ± 0,3 m ou plus | P005, à plus de 50 m |
| Côté droit sous caisse des deux voitures | **Estimé** | Voitures 4 et 5 de P005, de très loin |
| Raccord entre voitures 3 et 4 | **Estimé** | Aucune photo lisible : cadre placé côté voiture 4 par choix |
| Raccord entre voitures 2 et 3 de la MR3V | **Estimé** | Même remarque |
| Bogies | Transposé | Ceux de la motrice d’extrémité, sans la traverse avant |
| Intérieurs | Voir [INTERIEURS_MR.md](interieurs_mr.md) | P002, P003, P004 |
| Dessous du soufflet, passage intérieur | **Provisoire** | Remplissent les ouvertures |

Logos, numéros et films « en essais » sont absents.

## Contrôles

| Contrôle | MR6V | MR3V |
|---|---|---|
| Longueur de nez à nez | 107,97 m | 53,97 m |
| Largeur, hauteur pantographes repliés | 2,81 m et 3,99 m | 2,81 m et 3,99 m |
| Vide entre voitures | 0,91 m | 0,91 m |
| Triangles affichés | 316 428 | 174 785 |
| Faces dégénérées, échelles négatives | 0 et 0 | 0 et 0 |
| Faces à l’envers visibles autour des voitures 2 et 3 | 0,5 pour mille des rayons | 0,5 pour mille |

**Accord avec les photos sur la voiture 2**, jamais utilisée pour caler les caméras :

- P008 : 30 mm au plus en long et en hauteur, sur la petite baie et la porte voisines du raccord.
- P005 : 75 à 430 mm d’écart en long, qui grandit avec la distance ; 50 mm au plus en hauteur. Cette photo sert à placer les équipements après correction par le pas connu de 18 m, pas à vérifier les longueurs.

Superpositions : [P005](../../controle/superposition_MR6V_exterieur_P005.webp), [P008](../../controle/superposition_MR6V_exterieur_P008.webp). Détail des cotes : `controle/controle_MR6V_exterieur.json` et `controle_MR3V_exterieur.json`.

## Refaire les modèles

Depuis `outils/mod`, avec Blender 5.3 :

1. `blender --background --python modele_mr_extremite.py`
2. `blender --background --python modele_mr_intermediaire.py -- remorque`, puis `motrice`, puis `raccord`
3. `blender --background --python assemble_mr.py -- MR6V`, puis `MR3V`
4. `blender --background ../../maquettes/MR6V_exterieur.blend --python verif_mr_rames.py`
5. Même commande avec `rendu_mr_extremite.py -- SORTIE rame,raccord,remorque,motrice 1920 64` : images.

Corriger les scripts, jamais les `.blend`.
