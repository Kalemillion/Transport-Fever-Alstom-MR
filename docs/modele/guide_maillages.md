# Guide de création des maillages

## Règles générales

- Ne modéliser que ce qui change la silhouette ou accroche la lumière. Le reste va dans la texture normale.
- Normales vers l’extérieur, arêtes vives marquées, aucun trou visible entre deux pièces : les faire se chevaucher de quelques millimètres.
- Pas de face cachée : dessous de siège contre la paroi, intérieur de coffre fermé.
- Voiture de queue retournée par le jeu : ne pas construire de version en miroir.

## Pièce par pièce

| Pièce | MR3V et MR6V | MRV | Triangles visés (LOD0) |
|---|---|---|---|
| Caisse | Largeur 2,80 m, longueur 17,09 m (intermédiaire), 4 baies larges et 2 petites | Largeur 2,50 m, longueur 13,96 m, 2 baies larges et 2 petites | 4 000 à 6 000 |
| Face avant | Nez arrondi, anneau épais, pare-brise bombé | Pans coupés, filet, barre basse avec deux projecteurs | 4 000 à 6 000 |
| Porte, 6 par voiture | Vantaux de 0,94 m | Vantaux de 0,93 m, seuil saillant | 300 par vantail |
| Bogie | Châssis extérieur, coussin d’air, patin de frein | Châssis intérieur, roues libres, coffrets de captage | 2 500 à 4 000 |
| Toiture | Climatisation 4,1 m, coffret, antennes, pantographe | Climatisation 3,7 à 3,8 m, second coffret, antennes | 1 500 à 3 000 |
| Sous-caisse | Quatre coffres | Deux à trois coffres | 600 à 1 000 |
| Intérieur | Sièges sans pied, barres en Y, couronnes | Sièges, banquettes vertes, arceaux | 8 000 à 14 000 |
| Soufflet | Peau noire plissée, habillage intérieur | Même principe | 800 à 1 200 |
| Attelage | Tête, corps, coffret électrique | Même principe | 800 |

## Attention

- **Baies** : noir en bordure, verre légèrement en retrait. Bords à rayon constant, environ 8 cm.
- **Porte MR** : entraxe officiel de 6,00 m, largeur libre de 1,65 m. Ne pas déduire la largeur d’une photo de trois quarts.
- **Porte MRV** : entraxe de 4,60 m. Ne pas reprendre les 4,95 m du schéma d’étude.
- **Frotteur MRV** : seul l’encombrement est connu. Le garder simple tant qu’aucune photo proche n’est disponible.
- **Pupitre** : fermé en service. Un simple capot suffit.

## Contrôle avant export

Transformations appliquées, une seule carte UV propre, aucun sommet isolé, noms conformes, cotes relues avec `mesures_blender`.
