# Guide de modélisation Blender

## Point de départ

| Fichier | Contenu |
|---|---|
| `MR3V_blockout.blend`, `MR6V_blockout.blend`, `MRV_blockout.blend` | Rames complètes à l’échelle 1, volumes de contrôle |
| `MR_motrice_extremite.blend` | Voiture d’extrémité MR, extérieur détaillé ([fiche](modele_mr_extremite.md)) |
| `MR_remorque.blend`, `MR_motrice_intermediaire.blend`, `MR_raccord.blend` | Autres voitures MR et raccord, extérieur détaillé ([fiche](modeles_mr_intermediaires.md)) |
| `MR3V_exterieur.blend`, `MR6V_exterieur.blend` | Rames détaillées assemblées |
| `fbx/` | Une voiture par fichier, trois niveaux de détail |
| `renders/` | Sept vues par rame, et la vue calée sur la photo P008 |

Ce sont des **maquettes de volumes**, faites avec Blender 5.3 par `blender_maquettes.py`. Portes, baies, bandes et bogies sont à leur place. Le galbe, la toiture, le dessous et les sièges restent estimés ou hypothétiques. Ne pas affiner ces zones avant d’avoir les informations N01, N04, N08 et N13.

## Repère et unités

- Mètre, échelle 1. X vers l’avant de la voiture, Y vers la gauche, Z vers le haut.
- Origine de chaque voiture : centre de la porte 2, au niveau du rail.
- Appliquer rotation et échelle avant l’export. Aucune échelle négative.

## Collections

`References`, `Body`, `Front`, `Roof`, `Underframe`, `Bogies`, `Wheels`, `Doors`, `Windows`, `Interior`, `Intercirculation`, `Couplers`, `Lights`, `Equipment`, `Animations`, `Collision`, `LODs`.

`Equipment` contient le pantographe des MR, replié et levé ; il est vide pour la MRV, volontairement. `References` porte le plan de la rame à la bonne échelle.

## Noms, hiérarchie et pivots

| Objet | Nom | Pivot |
|---|---|---|
| Voiture | `M61xx-1`, `R4004-2`… (vide parent) | Centre, au rail |
| Vantail | `porte1_g_av` : porte, côté, vantail | Milieu du vantail, sur le flanc |
| Bogie | `bogie1` | Centre du bogie, au rail |
| Essieu | `bogie1_axeA` | Axe de l’essieu |
| Feux | `led_avant`, `led_arriere` | Origine de la voiture |

## Méthode

1. Ouvrir la maquette de la rame. Masquer `LODs` et `Collision`.
2. Caler les photos du dossier. La caméra de P008 est déjà calculée dans `scripts/entrees/camera_P008.json`.
3. Pour les MR, partir des rames `_exterieur`, déjà modélisées. Traiter la MRV à part.
4. Commencer par la face avant : c’est elle qui identifie la rame.
5. Remplacer les volumes un à un, sans déplacer les pivots.
6. Contrôler après chaque étape : longueur, largeur, entraxe des portes, superposition avec la photo.
7. Déplier les UV, poser les matériaux, exporter.

## Modèle maître MR

MR3V et MR6V partagent toutes leurs voitures. Un seul fichier de production suffit, avec trois voitures. La MRV a son propre fichier. Voir la [matrice de mutualisation](../rames/matrice_mutualisation.md).

## Refaire les maquettes

```
blender --background --factory-startup --python blender_maquettes.py -- MRV rendu fbx
```

À lancer depuis `outils/mod`. Cela **remplace** les fichiers de ce dossier : travailler sur une copie renommée.
