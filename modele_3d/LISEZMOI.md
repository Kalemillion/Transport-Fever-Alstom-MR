# Modèle 3D des MR3V, MR6V et MRV

*Français · [English](README.md)*

Les rames du mod Transport Fever 3, au niveau de détail le plus fin, pour d’autres logiciels.

| Fichier | Contenu | Longueur | Triangles |
|---|---|---|---|
| `MR3V.glb` | Rame de 3 voitures | 54 m | 155 158 |
| `MR6V.glb` | Rame de 6 voitures | 108 m | 289 198 |
| `MRV.glb` | Rame de 3 voitures | 46,12 m | 140 415 |
| `mr_extremite.glb`, `mr_motrice.glb`, `mr_remorque.glb` | Voitures des MR3V et MR6V | 18 m | 44 146 à 55 506 |
| `mrv_extremite.glb`, `mrv_remorque.glb` | Voitures de la MRV | 15,64 et 14,85 m | 50 988 et 38 439 |
| `alstom_mr.blend` | Tout, une collection par rame et par voiture | | |

![MR3V](apercu_MR3V.webp)
![MRV](apercu_MRV.webp)
![Intérieur de la MR6V](apercu_interieur_MR6V.webp)

- glTF 2.0 binaire, textures comprises, unité en mètres, échelle 1. Les longueurs sont celles du jeu, attelages non comptés.
- Blender : ouvrir `alstom_mr.blend` (version 5.3) et afficher la collection voulue ; seule la MR6V l’est au départ. Z vers le haut, dessus du rail à 0, avant vers +X.
- Chaque vantail, bogie et essieu est un objet à part, avec son point de pivot.
- Portes fermées, soufflets droits, feux blancs en tête et rouges en queue. Sur les voitures seules, feux blancs.
- Les surfaces lumineuses sont des matières émissives : aucune lampe n’est exportée.

Laissés de côté : animations, usure, recoloration, sons et niveaux éloignés. Contrôlé dans Blender seulement.

Refaire : `python outils/mod/export_3d.py`, après avoir construit le mod. Droits : voir le [README](../README.md#droits).
