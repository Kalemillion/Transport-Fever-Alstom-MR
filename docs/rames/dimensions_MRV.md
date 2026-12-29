# Dimensions MRV

> Statuts et confiance : voir [la règle de notation](../sources/modele_de_donnees.md). La confiance est un indice de jugement, pas une probabilité.

| ID | Cote | Valeur (m) | Plage | Statut | Conf. | Méthode | Source |
|---|---|---|---|---|---|---|---|
| MRV-024 | Entraxe des portes dans une voiture | 4,6 | 4,5 à 4,72 | MESURÉE | 76 | Ajustement projectif 1D sur 9 portes de la vue latérale I-01 (résidu ≈ 44 mm), échelle : 47,0 m, nez corrigé de la profondeur | M03 |
| MRV-025 | Entraxe des portes à travers l’intercirculation | 5,78 | 5,65 à 5,93 | MESURÉE | 74 | Ajustement projectif 1D sur 9 portes de la vue latérale I-01 (résidu ≈ 44 mm), échelle : 47,0 m, nez corrigé de la profondeur ; portes de part et d'autre de l'intercirculation | M03 |
| MRV-026 | Pas de voiture (origine à origine) | 14,98 | 14,65 à 15,37 | RECOUPÉE | 82 | Ajustement projectif 1D sur 9 portes de la vue latérale I-01 (résidu ≈ 44 mm), échelle : 47,0 m, nez corrigé de la profondeur ; l'étude indique des voitures de 15 m | M03, [S006](https://www.iledefrance-mobilites.fr/medias/portail-idfm/70e6fed5-1b76-4b48-a0b0-57abf323d236_Livret+3_AVPm+2.1.pdf) |
| MRV-027 | Largeur de caisse | 2,5 | 2,48 à 2,52 | CONFIRMÉE | 95 | Communiqués 2023 et 2025 | [S008](https://www.alstom.com/fr/press-releases-news/2025/6/livraison-de-la-premiere-rame-et-demarrage-des-essais-de-la-ligne-18) |
| MRV-028 | Hauteur maximale au-dessus du rail | 3,95 | 3,85 à 4,05 | MESURÉE | 55 | Lecture verticale sur l'orthophoto de I-01, calée sur le seuil nominal de 1,10 m (dessus CVC) | M03 |
| MRV-029 | Hauteur du seuil au-dessus du rail | 1,1 | 1,05 à 1,12 | RECOUPÉE | 82 | Wikipédia EN (1 100 mm) ; 1,11 m lu sur photo | [S011](https://en.wikipedia.org/wiki/MRV_(Paris_Metro)), M03 |
| MRV-030 | Longueur de caisse, voiture intermédiaire | 13,96 | 13,65 à 14,32 | RECOUPÉE | 84 | Ajustement projectif 1D sur 9 portes de la vue latérale I-01 (résidu ≈ 44 mm), échelle : 47,0 m, nez corrigé de la profondeur ; l'étude L18 cote 13 950 mm | M03, [S007](https://www.iledefrance-mobilites.fr/medias/portail-idfm/30cead75-f0ca-4815-8223-ae3f284b129d_Livret+4_AVPm+2.1.pdf) |
| MRV-031 | Longueur d’intercirculation | 0,89 | 0,86 à 0,91 | RECOUPÉE | 82 | Ajustement projectif 1D sur 9 portes de la vue latérale I-01 (résidu ≈ 44 mm), échelle : 47,0 m, nez corrigé de la profondeur ; l'étude L18 cote 900 mm | M03, [S007](https://www.iledefrance-mobilites.fr/medias/portail-idfm/30cead75-f0ca-4815-8223-ae3f284b129d_Livret+4_AVPm+2.1.pdf) |
| MRV-032 | Joint du carénage de nez (X local) | 7,02 | 6,88 à 7,18 | MESURÉE | 74 | Ajustement projectif 1D sur 9 portes de la vue latérale I-01 (résidu ≈ 44 mm), échelle : 47,0 m, nez corrigé de la profondeur ; X depuis le centre de la porte 2 | M03 |
| MRV-033 | Pointe du nez (X local) | 8,08 | 8,02 à 8,16 | MESURÉE | 82 | Trois photos CC0 calées ensemble (P015, P016, P018), lèvre basse dans l'axe ; I-01 donne le même coin de lèvre (7,92 m) | M08 |
| MRV-034 | Bout d’attelage (X local) | 8,66 | 8,58 à 8,76 | MESURÉE | 78 | Face d'accouplement, même calage : 2 × (14,98 + 8,66) = 47,3 m, donc les 47 m officiels comptent les attelages | M08 |
| MRV-035 | Largeur visible des deux vantaux | 1,85 | 1,81 à 1,9 | MESURÉE | 75 | Ajustement projectif 1D sur 9 portes de la vue latérale I-01 (résidu ≈ 44 mm), échelle : 47,0 m, nez corrigé de la profondeur | M03 |
| MRV-036 | Passage libre de porte | 1,65 | 1,65 à 1,65 | RECOUPÉE | 78 | Étude L18 (1 650 mm), cohérent avec les vantaux mesurés | [S007](https://www.iledefrance-mobilites.fr/medias/portail-idfm/30cead75-f0ca-4815-8223-ae3f284b129d_Livret+4_AVPm+2.1.pdf) |
| MRV-037 | Hauteur libre de porte | 2 | 1,88 à 2,1 | ESTIMÉE | 38 | Hauteur visible des vantaux 2,13 m moins recouvrement supposé | M03 |
| MRV-038 | Bas de caisse (Z) | 0,94 | 0,9 à 0,98 | MESURÉE | 65 | Lecture verticale sur l'orthophoto de I-01, calée sur le seuil nominal de 1,10 m | M03 |
| MRV-039 | Limite gris / blanc (Z) | 1,34 | 1,3 à 1,38 | MESURÉE | 70 | Lecture verticale sur l'orthophoto de I-01, calée sur le seuil nominal de 1,10 m | M03 |
| MRV-040 | Limite blanc / bleu (Z) | 1,92 | 1,88 à 1,96 | MESURÉE | 72 | Lecture verticale sur l'orthophoto de I-01, calée sur le seuil nominal de 1,10 m | M03 |
| MRV-041 | Bas des baies (Z) | 2,04 | 2 à 2,08 | MESURÉE | 72 | Lecture verticale sur l'orthophoto de I-01, calée sur le seuil nominal de 1,10 m | M03 |
| MRV-042 | Haut des baies (Z) | 3,03 | 2,98 à 3,08 | MESURÉE | 72 | Lecture verticale sur l'orthophoto de I-01, calée sur le seuil nominal de 1,10 m | M03 |
| MRV-043 | Haut des portes (Z) | 3,23 | 3,18 à 3,28 | MESURÉE | 72 | Lecture verticale sur l'orthophoto de I-01, calée sur le seuil nominal de 1,10 m | M03 |
| MRV-044 | Haut du bandeau bleu (Z) | 3,34 | 3,29 à 3,39 | MESURÉE | 70 | Lecture verticale sur l'orthophoto de I-01, calée sur le seuil nominal de 1,10 m | M03 |
| MRV-045 | Épaule de toiture (Z) | 3,65 | 3,58 à 3,72 | ESTIMÉE | 55 | Lecture verticale sur l'orthophoto de I-01, calée sur le seuil nominal de 1,10 m | M03 |
| MRV-046 | Dessus de toiture nue (Z) | 3,68 | 3,6 à 3,76 | ESTIMÉE | 45 | Interpolation | M03 |
| MRV-047 | Sommet du nez (Z) | 3,8 | 3,7 à 3,9 | ESTIMÉE | 50 | Lecture verticale sur l'orthophoto de I-01, calée sur le seuil nominal de 1,10 m corrigé de la profondeur | M03 |
| MRV-048 | Dessus de climatisation (Z) | 3,93 | 3,85 à 4,02 | ESTIMÉE | 55 | Lecture verticale sur l'orthophoto de I-01, calée sur le seuil nominal de 1,10 m | M03 |
| MRV-049 | Empattement de bogie | 2,28 | 2,22 à 2,35 | MESURÉE | 76 | I-01 : 2,27 / 2,29 / 2,31 m ; P016 : 2,27 m | M03, M08 |
| MRV-050 | Centre de bogie, voiture 2 (X local, ±) | 4,75 | 4,65 à 4,85 | MESURÉE | 72 | Vue I-01, roues ramenées à leur plan : 4,72 et 4,77 m | M03 |
| MRV-051 | Centre de bogie avant, extrémité (X local) | 4,93 | 4,85 à 5,02 | MESURÉE | 80 | I-01 : 4,89 m ; P016 : 4,97 m | M03, M08 |
| MRV-052 | Centre de bogie arrière, extrémité (X local) | -4,87 | -4,97 à -4,77 | MESURÉE | 74 | Vue I-01 | M03 |
| MRV-053 | Diamètre de roue | 0,84 | 0,78 à 0,88 | ESTIMÉE | 52 | Vue I-01 | M03 |
| MRV-054 | Hauteur intérieure sous plafond | 2,2 | 2,05 à 2,4 | HYPOTHÉTIQUE | 28 | Épaule 3,65 − épaisseur de toit supposée 0,35 − plancher 1,10 | M03 |

Plans : [rame](../../plans/svg/rame_MRV.svg), [extrémité](../../plans/svg/voiture_MRV_extremite.svg), [intermédiaire](../../plans/svg/voiture_MRV_intermediaire.svg).
