# Protocole de contrôle et résultats

Les 26 points du § 25. « Fait sur maquette » ne préjuge pas du futur modèle détaillé.

| N° | Point | Méthode | Tolérance | État au 26 décembre 2026 |
|---|---|---|---|---|
| 1 | Longueur | Boîte englobante de chaque voiture | ± 0,05 m par voiture | Fait sur maquette : MR3V 53,99 ; MR6V 107,99 ; MRV 46,11 m pour 54, 108 et 47 |
| 2 | Largeur | Boîte englobante de la caisse | ± 0,02 m | Fait sur maquette : MR3V 2,80 ; MR6V 2,80 ; MRV 2,50 m |
| 3 | Hauteur | Point haut hors pantographe | ± 0,05 m | Fait : 3,94 et 3,93 m avec climatisation ; source : 4,0 m arrondis |
| 4 | Silhouette | Superposition avec P008, puis P016 | 2 % de la hauteur | Fait pour la MR6V, écart visible sur le galbe du toit au nez |
| 5 | Courbure frontale | Superposition de face avec P010 et P018 | 3 cm sur le contour | Fait de profil seulement |
| 6 | Vitrages | Superposition avec P008 et P020 | 3 cm | Fait : MR6V visuel ; MRV 32 mm d’écart quadratique moyen sur 18 points, échelle ajustée |
| 7 | Portes | Entraxe et largeur sur le modèle | 2 cm | Fait sur maquette |
| 8 | Fenêtres | Même méthode | 2 cm | Fait sur maquette |
| 9 | Bogies | Centres et empattement | 3 cm | Cotes appliquées ; positions MR recoupées, MRV mesurées |
| 10 | Roues | Diamètre | 2 cm | Cotes appliquées ; valeur réelle à confirmer |
| 11 | Toiture | Superposition avec P005, P008 et P020 | 10 cm | Partiel |
| 12 | Équipements | Liste des composants cochée sur photo | aucun oubli | À faire sur le modèle détaillé |
| 13 | Intercirculations | Soufflet fermé en courbe serrée | aucun jour | À faire en jeu |
| 14 | Intérieur | Vue depuis le point de P002 et P013 | disposition conforme | Implantation hypothétique |
| 15 | Couleurs | Rendu neutre comparé aux teintes estimées | écart ΔE < 5 | À faire |
| 16 | Livrée | Superposition des limites de couleur | 2 cm | Limites horizontales faites ; courbe du nez approchée |
| 17 | Marquages | Position et taille sur photo | 2 cm | À faire |
| 18 | Éclairage | Blanc devant, rouge derrière, inversion | conforme | À faire en jeu |
| 19 | Animations | Porte : 0,07 m puis 0,83 m | sans collision | Fait dans Blender, à faire en jeu |
| 20 | Sons | Écoute par une personne | jugement humain | Non fait : aucun son produit |
| 21 | Performances ferroviaires | Temps de 0 à la vitesse maximale | ± 10 % du calcul | À faire en jeu |
| 22 | Courbes | Rayon le plus serré admis | pas de collision entre caisses | À faire en jeu |
| 23 | Gares | Quai de 110 m et de 60 m, portes et voyageurs | échanges sur les trois portes | À faire en jeu |
| 24 | Changement de sens | Terminus en cul-de-sac | feux et pantographes corrects | À faire en jeu |
| 25 | Performances graphiques | 20 MR6V à l’écran, avec et sans le mod | moins de 10 % d’images perdues | À faire en jeu |
| 26 | Moteur sans erreur | Journal du jeu après chargement | aucune erreur liée au mod | À faire en jeu |

## Superposition MR6V et photo P008

![Superposition](../../controle/superposition_MR6V_P008.webp)

La maquette est rendue avec la caméra calculée sur la photo. Portes, baies, limite basse du bleu sur le flanc et pantographe tombent en place. Quatre écarts restent visibles : la climatisation de la maquette est un peu trop haute ; le contour du pare-brise s’écarte de l’anneau réel ; le bleu réel commence à descendre dès la porte avant, celui de la maquette seulement au joint du nez ; la limite entre blanc et gris ne peut pas être jugée, car la photo montre la livrée d’essai. Les bogies ne se vérifient pas ici, une clôture les cache.

Cette superposition n’est pas une preuve indépendante : la photo P008 a servi aux mesures. Le contrôle indépendant porte sur la MRV.

## Contrôle indépendant de la MRV

La photo P020 n’a servi à aucune mesure. Les 18 points relevés sur la remorque retrouvent les cotes du dossier avec un écart quadratique moyen de **32 mm, 50 mm au plus**.

**Portée : les proportions, pas l’échelle.** Le calcul ajuste l’échelle et la perspective sur ces mêmes points. La taille absolue repose sur les longueurs officielles : 47 m pour la rame, 13,95 m pour la caisse de l’étude.

Second calcul, avec la caisse de 13,96 m comme seule échelle : l’entraxe des portes ressort à 4,55 m. L’étude de 2022 annonçait 4,95 m : cette valeur est exclue.

## Maquettes

| Rame | Longueur nez à nez | Largeur | Triangles par voiture (LOD0, 1, 2) |
|---|---|---|---|
| MR3V | 53,99 m | 2,80 m | MR6 extremite panto : 14068, 372, 66 ; MR6 intermediaire : 7034, 362, 48 |
| MR6V | 107,99 m | 2,80 m | MR6 extremite panto : 14068, 372, 66 ; MR6 intermediaire : 7034, 362, 48 ; MR6 intermediaire panto : 7370, 362, 48 |
| MRV | 46,11 m | 2,50 m | MRV extremite : 12644, 336, 66 ; MRV intermediaire : 5794, 330, 48 |
