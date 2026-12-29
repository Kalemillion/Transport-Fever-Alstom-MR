# Fiche d’essai

**Essais des révisions 1 à 8. Depuis le 28 décembre 2026, le mod est séparé en deux : voir la [fiche de sortie](fiche_sortie.md).**

Dossier `kalemillion_gpe_essai`, identifiant de mod `kalemillion_alstom_mr` (choisi par l’utilisateur le 28 décembre) : MR3V, MR6V et MRV. **La révision 6 a été vue en jeu le 28 décembre, avec des voyageurs et les portes ouvertes en gare : bonne, sauf le capot de tête, encore trop blanc de nuit. La révision 8 corrige ce capot (révision 7, jamais installée seule) et apporte l’intérieur détaillé de la MRV ; elle est installée depuis le 28 décembre et vue en partie en jeu le même jour (rames vides, à l’arrêt).** Reste la fluidité, pas mesurée. Ne pas le publier.

![Intérieur de la MR6V, révision 6, relu depuis les fichiers du mod et rendu dans Blender](../../controle/essai_MR6V_interieur.webp)

![MR6V de la révision 3, relue et rendue dans Blender](../../controle/essai_MR6V.webp)

![MRV de la révision 3, relue et rendue dans Blender](../../controle/essai_MRV.webp)

## Installer

Copier le dossier `kalemillion_gpe_essai` dans `C:\Users\Public\Documents\Steam\RUNE\3493540\local\staging_area`, jeu fermé. Activer ensuite « Grand Paris Express (essai technique) » dans une **partie de test**, pas dans une partie importante.

Les rames sont disponibles à toutes les dates.

Pour revenir en arrière : décompresser `kalemillion_gpe_essai_revision6.zip` à la même place. Les révisions 1 à 5 ont l’ancien identifiant : y revenir ferait perdre les véhicules achetés.

## Révision 8 vue en jeu (28 décembre, carte d’essai, une MRV et une MR6V vides et arrêtées)

| Point | Résultat |
|---|---|
| Intérieur de la MRV, de jour | Conforme au modèle : sièges, bancs, barres, panneau rouge, passages ; aucun trou vu sur six vues |
| Capot de la MR6V, 22 h, vue embarquée | Beige clair (210, 196, 175), rien de brûlé |
| Capot de la MRV, 22 h, vue embarquée | Très clair (246, 234, 214), à la limite du blanc sans l’atteindre |
| MRV de nuit, de l’extérieur | Salle éclairée d’un bout à l’autre |
| Salle et capots vus de la salle, de nuit | Pas regardés : partie en pause |
| Voyageurs dans la MRV, passages en marche, fluidité | Pas regardés |

![Intérieur de la MRV en jeu, de jour](../../controle/jeu_revision8_jour.webp)

![De nuit : MRV de l’extérieur, puis capots de la MRV et de la MR6V en vue embarquée](../../controle/jeu_revision8_nuit.webp)

## Révision 8 : ce qui change

- **Intérieur de la MRV détaillé** : sièges, strapontins, place pour fauteuil roulant, appuis, bancs, barres, plafond, passage. Voir [INTERIEURS_MRV.md](../modele/interieurs_MRV.md).
- Voyageurs de la MRV assis sur les vrais sièges : 18 par motrice, 16 par remorque ; 9 et 13 debout.
- Lumière de la MRV réglée comme celle des MR : 142 à 170 lux, capot sans zone brûlée d’après le calcul.
- Rien ne change sur les MR depuis la révision 7.

![Intérieur de la MRV, révision 8, relu depuis les fichiers du mod et rendu dans Blender](../../controle/essai_MRV_interieur.webp)

| Contrôle hors jeu | Résultat |
|---|---|
| `controle_mod.py` | 555 réussis, 0 échec |
| `tf3.py` | 309 renvois, 0 manquant |
| `check_mod.py`, MRV | Aucun problème |
| Surfaces confondues graves | 9 : 6 sur le nez des MR, déjà connues ; 2 cachées derrière le capot de la MRV ; 1 dans sa vue lointaine |

À regarder en jeu : voyageurs assis et debout dans la MRV, capots de nuit (MR et MRV), sièges vus de près, fluidité.

## Révision 7 : ce qui change

Le capot ne recevait pas trop de lumière : c’est son reflet qui brûlait. Dans le shader du jeu (`light_util.fs`), le reflet des lampes s’ajoute à la couleur sans dépendre de la brillance ; rendre la matière mate n’aurait rien changé.

- Lignes de lumière de la voiture de tête arrêtées 1,20 m plus tôt vers le nez.
- Petite rampe en travers au-dessus du pare-brise, pour que le dessus du capot ne tombe pas dans l’ombre.
- Capot un peu moins clair : `#CDC5BE` au lieu de `#E2DAD3`.

Calculé avec la formule du jeu, calée sur les captures de la révision 6 (blanc brûlé au-dessus de 1,4 environ) :

| Capot, vu de la salle | Révision 6 | Révision 7 |
|---|---|---|
| Maximum | 2,6 | 1,1 |
| Part brûlée | 35 à 50 % | 0 % |
| Salle, à 80 cm du sol | 143 à 172 lux | 143 à 172 lux |

Rien d’autre ne change dans les modèles. À revoir en jeu, de nuit : capot depuis la salle et en vue embarquée.

## Révision 6 vue en jeu (28 décembre, partie « Île-de-France », MR6V R0031 et R0032)

| Point | Résultat |
|---|---|
| Voyageurs assis | Sur les coussins, pieds au sol |
| Voyageurs debout | Au sol, hors des barres sur les vues prises |
| Portes ouvertes en gare | Vantaux en place, aucun trou ; ruban orange et lampes de montant visibles |
| Tissu, de près | Dessin net, bleu et rouge conformes au réglage |
| Passage à 25 m | Vues à 19, 23, 27 et 34 m : aucun saut vu, mais les sièges se devinent à peine de l’extérieur |
| Nuit, salle | Équilibrée d’un bout à l’autre, tissu lisible |
| Nuit, capot | Dessus brûlé vu de la salle ; beige clair et lisible en vue embarquée |
| Intérieur de la MRV, fluidité | Pas regardés |

![Révision 6 en jeu, de jour : portes ouvertes et voyageurs](../../controle/jeu_revision6_jour.webp)

![Révision 6 en jeu, à 22 h](../../controle/jeu_revision6_nuit.webp)

Changer l’identifiant d’un mod oblige à racheter les véhicules et fait perdre leurs voyageurs : garder `kalemillion_alstom_mr6v`, choisi ensuite par l’utilisateur. Les archives zip des révisions 1 à 5 portent encore l’ancien identifiant.

## Révision 6 : ce qui change

Éclairage des salles, selon la charte d’Île-de-France Mobilités (S034, p. 32 à 38) et les photos. En révision 5, vue en jeu à 22 h, les bouts des voitures recevaient 2,4 fois plus de lumière que le milieu et le capot éblouissait.

- **Salle :** 143 à 172 lux à 80 cm du sol sur toute la rame, intercirculations comprises, pour 150 demandés. Seuils des portes : 69 à 86 lux pour 75 demandés sur les MR, 73 à 92 sur la MRV. Échelle du jeu : 150 lux = 1,5, comme sur le MI20. Valeurs calculées, pas mesurées en jeu.
- **Portes des MR :** ruban orange allumé et lampe ronde au pied de chaque montant, comme sur P002.
- **Teinte :** blanc plus chaud, pour 4 500 K.
- **Tissu des sièges des MR :** dessin d’Île-de-France Mobilités repris du MI20 et réglé sur les photos des MR, avec relief. Deux textures, 17 Mo. La MRV n’en reçoit que les teintes : ses sièges sont encore provisoires.

## Révision 5 vue en jeu (27 décembre, à l’arrêt)

| Point | Résultat |
|---|---|
| Chargement | Aucune erreur du mod dans le journal du jeu |
| Salles des trois voitures, de jour | Sièges, barres, sol et plafond en place, aucun trou vu |
| Capot fermé et pupitre caché | Conformes ; le pupitre apparaît quand la caméra coupe le capot |
| À travers les vitres, de 20 à 140 m | Aucun saut gênant sur six vues fixes |
| Nuit | Salle éclairée, mais trop blanche aux bouts et sur le capot : corrigé en révision 6 |
| Portes en gare vues de l’intérieur, voyageurs, fluidité | Pas essayés |

![Poste de tête, coupes prises en jeu](../../controle/jeu_revision5_tete.webp)

![Salles, coupes prises en jeu](../../controle/jeu_revision5_salles.webp)

## Révision 5 : ce qui change

- **Intérieurs détaillés des MR3V et MR6V** : plafond, barres, sièges, sol, poste de tête. Voir [INTERIEURS_MR.md](../modele/interieurs_mr.md), avec le statut de chaque partie. La MRV garde son intérieur provisoire.
- Voyageurs assis placés sur les nouveaux sièges, voyageurs debout autour des barres.
- Pupitre sous son **capot fermé**, comme en service automatique. Les commandes de P001 sont modélisées dessous : une caméra passée à travers le capot les découvre.
- Motif du sol, dessin du tissu et pupitre caché : dessinés à moins de 25 m seulement.

Triangles par rame entière (révisions 6 et 7) :

| Distance | MR3V | MR6V | MRV |
|---|---|---|---|
| 0 à 25 m | 167 362 | 313 152 | 95 564 |
| 25 à 60 m | 109 867 | 206 276 | 72 743 |
| 60 à 150 m | 85 182 | 165 882 | 48 506 |
| 150 à 400 m | 38 543 | 73 912 | 35 445 |
| 400 à 1 600 m | 7 958 | 9 296 | 7 092 |

De 60 à 150 m, les MR ont environ 45 % de triangles de plus qu’en révision 4. À surveiller si plusieurs rames ralentissent le jeu.

### À essayer en jeu

| N° | Essai | Attendu |
|---|---|---|
| 1 | Ouvrir la partie de test | Les rames s’affichent, aucun message d’erreur |
| 2 | Caméra embarquée des MR, puis caméra libre dans chaque voiture, de jour et de nuit | Aucun trou, aucun scintillement, intérieur éclairé |
| 3 | Regarder à travers les vitres en s’éloignant jusqu’à 150 m | Pas de saut visible à 25 m et à 60 m |
| 4 | Portes ouvertes en gare | Vantaux bleus à l’intérieur, sans jour |
| 5 | Tête de rame : capot fermé, puis caméra glissée dessous | Écran, cadrans, boutons et manipulateur |
| 6 | Voyageurs, sur une carte avec une ville | Assis sur les coussins, debout au sol, hors des barres |

### Contrôles faits hors jeu (révisions 6 et 7)

| Contrôle | Résultat |
|---|---|
| `controle_mod.py` | 519 réussis, 0 échec |
| `outils/controle/tf3.py` du dossier `Trains` | 309 renvois, 0 manquant ; 0 tangente incohérente |
| `check_mod.py`, les deux familles | Aucun problème |
| `surfaces_confondues.py`, surfaces confondues graves | 8, comme en révision 4 ; aucune dans les intérieurs |

## Révision 3 : ce qui change

- Extérieurs détaillés à la place des volumes simplifiés : [MR](../modele/modeles_mr_intermediaires.md), [MRV](../modele/modeles_MRV.md). Les MR3V et MR6V partagent les mêmes voitures.
- Pantographes des voitures 3 et 4 de la MR6V remis au bon bout.
- MRV ramenée à 46,12 m de nez à nez, d’après trois photos. Nez, attelage et bogies déplacés.
- Mailles passées par les outils du dossier `Trains` : faces cachées retirées, allègement fidèle, occlusion, tangentes, recherche de surfaces confondues.

![Les deux rames en courbe de 55 m, dehors et dedans, rendues dans Blender](../../controle/essai_courbe.webp)

Triangles par rame entière (révision 4) :

| Distance | MR3V | MR6V | MRV |
|---|---|---|---|
| 0 à 25 m | 121 511 | 225 296 | 95 564 |
| 25 à 60 m | 93 224 | 172 656 | 72 743 |
| 60 à 150 m | 58 918 | 114 336 | 48 506 |
| 150 à 400 m | 41 452 | 77 708 | 35 445 |
| 400 à 1 600 m | 8 762 | 10 100 | 7 092 |

## Résultats de la révision 3 (27 décembre 2026, vue en jeu par la Passerelle)

![Révision 3 en jeu : nez, soufflets en courbe, nuit ; MR6V à gauche, MRV à droite, puis nuit](../../controle/essai_jeu_revision3.webp)

| N° | Essai | Résultat |
|---|---|---|
| 1 | Partie enregistrée avec la révision 2 | **Bon** : elle s’ouvre, les deux rames ont leur nouvel aspect |
| 2 | Tour des rames de près, de jour | **Bon** : aucun trou. Stries d’ombrage près des nez : corrigées dans la révision 4. Le scintillement ne peut pas être jugé sur des images fixes |
| 3 | Zoom arrière, vues avant et après chaque niveau, jusqu’à 430 m | **Bon** pour la forme |
| 4 | Courbe serrée, dehors et dedans | **Bon** : soufflets fermés |
| 5 | Portes fermées | **Bon** : pas de jour. Portes en mouvement : à revoir, les rames étaient arrêtées en ligne |
| 6 | Feux | **À corriger** : justes de près, de jour et de nuit ; à partir du troisième niveau (60 m), anneau rouge aux deux bouts |
| 7 | Pantographes de la MR6V | **Bon** : voitures 1, 3, 4 et 6, au contact du fil |
| 8 | MRV sur voie non électrifiée | À essayer |
| 9 | Voyageurs | À essayer, sur une carte avec une ville |

![Feux de la révision 3 en jeu, à environ 50, 75, 100 et 200 m : avant et arrière de la MRV, puis de la MR6V](../../controle/essai_jeu_revision3_feux.webp)

## Révision 4 : ce qui change

- **Feux de loin.** `skipFromLod` valait 2, comme sur les trains du jeu, qui n’ont que trois niveaux. Le jeu n’animait donc plus rien à partir du troisième, et le rouge restait affiché à l’avant. Il vaut maintenant 5, comme le nombre de niveaux. Un contrôle le vérifie.
- **Stries près des nez.** L’allègement déviait l’orientation des surfaces lisses, jusqu’à 9° sur les nez. L’écart est ramené à 2° environ de près et sous 4° au deuxième niveau, pour 98 % des points.
- **Ombre des nez** adoucie : les taches sombres en bas du nez des MR disparaissent.

![Nez MR, puis MRV : révision 3 à gauche, révision 4 à droite, rendus dans Blender](../../controle/essai_revision4_ombrage.webp)

## Résultats de la révision 4 (27 décembre 2026)

![Révision 4 en jeu : feux de la MR6V, feux de la MRV, à environ 40, 75, 110 et 205 m ; puis nez de près](../../controle/essai_jeu_revision4.webp)

| N° | Essai | Résultat | Vu par |
|---|---|---|---|
| 1 | Zoom arrière, face à l’avant puis à l’arrière | **Bon** : anneau blanc à un bout, rouge à l’autre, à toute distance | Utilisateur ; Passerelle, à environ 40, 75, 110 et 205 m |
| 2 | Nez de près, en plein soleil | **Bon** : peinture lisse | Utilisateur ; Passerelle |
| 3 | Les rames roulent, caméra proche | **Bon** : aucun scintillement | Utilisateur |
| 4 | Arrêt en gare | **Bon** : portes sans jour | Utilisateur |
| 5 | MRV sur voie non électrifiée | **Bon** : refusée | Utilisateur |
| 6 | Voyageurs, sur une carte avec une ville | **À essayer** : assis sur les sièges, debout au sol, entrée par les trois portes | |

Les vues de la Passerelle ont été prises rames arrêtées, à midi. Il y reste de fines hachures sur les surfaces éclairées de biais : bas des nez, parois intérieures vues par le pare-brise. L’ombre de la caténaire sur le toit a le même bord en dents de scie : elles viennent donc sans doute des ombres du jeu, pas du modèle.

## Défauts connus de la révision 4

- Intérieurs provisoires : sol, parois, barres et sièges simples.
- Dernier niveau de détail (à partir de 400 m) : soufflets rigides, petites taches sombres sous le nez des MR.
- Pantographe fixe, à 5,90 m du rail.
- Aucun logo, aucun numéro, aucune salissure.
- Sons du jeu, génériques.
- Le bleu est le même sur les trois rames : celui de la charte IDFM. Sur les photos, il paraît plus soutenu.
- Huit petites zones de surfaces presque confondues restent signalées : six au bord de l’anneau et des feux de la MR, de moins de 0,5 dm² ; une sous la remorque MR (1 dm²) ; une sous la MRV (4 dm²), dans la seule vue de 60 à 150 m.

## Contrôles faits hors jeu (révision 4)

| Contrôle | Résultat |
|---|---|
| `controle_mod.py` : maillages, textures, animations, longueurs, soufflets, feux, sièges, renvois | 437 réussis, 0 échec |
| `outils/controle/tf3.py` du dossier `Trains` | 286 renvois, 0 manquant ; 0 tangente incohérente |
| `check_mod.py`, les deux familles | Aucun problème |
| `surfaces_confondues.py`, surfaces confondues graves | 8, contre 247 au départ |

Détail : [controle_mod_essai.json](../../controle/controle_mod_essai.json). Les rames ont été relues depuis les fichiers du mod et rendues dans Blender comme le jeu les dessine, l’arrière des faces étant invisible.

## Reconstruire

Depuis `outils/mod` : `python reconstruire_mod.py T`, où `T` est un dossier temporaire. Le script part des modèles de `maquettes`, refait le mod, puis le contrôle. Il n’installe rien dans le jeu.

Il lit les outils du dossier `Trains` sans les modifier. S’il n’est pas à sa place habituelle, donner son chemin dans la variable `TRAINS`.

# Historique

### Résultats de la révision 1 (27 décembre 2026, version du jeu 40464)

| N° | Essai | Résultat rapporté par l’utilisateur |
|---|---|---|
| 1 | Ouverture de la partie | Bon |
| 2 | Dépôt | Bon |
| 3 | Capacités et vitesses affichées | Bon |
| 4, 5 | Voie sans caténaire | Le jeu ne distingue que « électrifié » et « non électrifié ». **À corriger** : électrique seulement |
| 6 | MR6V sur voie électrifiée | Bon |
| 7 | Portes à droite, puis à gauche | Bon |
| 8 | Voyageurs | Pas testé |
| 9 | Feux au terminus | Bon |
| 10 | Courbe serrée | **À corriger** : grand vide entre les soufflets. Positions lues dans le jeu, rayon 55 m : 21 à 60 cm d’écart sur les bords |
| 11 | Nuit | Bon |
| 12 | Caméra embarquée | Bon |
| 13 | Zoom arrière | Bon |

Inspection du même jour par la Passerelle, rames arrêtées, à midi et à 22 h :

- Confirmé sur les vues : archet au contact du fil, feux rouges à l’arrière, éclairage intérieur, roues sur les rails.
- Vu en plus : un filet de jour au bord des vantaux, de biais.
- La carte de test n’a aucun habitant : les voyageurs ne peuvent pas y être essayés.
- Frotteur de la MRV du côté du troisième rail, mais 17 cm au-dessus de celui de `ratp_tracks`. La hauteur réelle du rail de la ligne 18 n’est pas connue.

![Vide entre les soufflets de la révision 1, MR6V en jeu](../../controle/essai_jeu_revision1.webp)

### Changements de la révision 2

- Soufflets souples, dehors et dedans : chaque moitié suit sa voiture et la voisine, comme sur l’ETR 450 du jeu.
- En courbe, la caisse s’appuie sur ses deux bogies. Avant, elle suivait le milieu de la voie et ses bouts débordaient.
- Chants noirs autour des vantaux : plus de jour quand on regarde de biais.
- La MRV exige une voie électrifiée, comme les MR. Elle roule donc aussi sur les voies à troisième rail du mod `ratp_tracks`.

### Résultats de la révision 2 (27 décembre 2026, vue en jeu par la Passerelle)

![Soufflets de la révision 2 en jeu : MR6V, puis MRV](../../controle/essai_jeu_revision2.webp)

| N° | Essai | Résultat |
|---|---|---|
| 1 | Courbe de 55 m, de près, dehors, dessus et dedans | **Bon** : aucun vide, MR6V et MRV |
| 2 | Bogies dans la même courbe | **Bon** : sous la caisse, roues sur les rails |
| 3 | Même courbe, vue de 130, 200 et 300 m | **Bon** : aucun vide. Le jeu affichait encore le modèle détaillé ; le niveau suivant n’a donc pas été vu |
| 4 | MRV sur voie non électrifiée | À essayer : elle doit être refusée |
| 5 | Bords des portes, de biais | **Bon** : le filet clair a disparu |
| 6 | Voyageurs, sur une carte avec une ville | À essayer : assis sur les sièges, debout au sol, entrée par les trois portes |

Rames vues à l’arrêt seulement.
