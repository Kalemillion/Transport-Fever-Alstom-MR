# Fiches de performances : matériel réel et jeu

Chaque écart est justifié. Les valeurs du jeu sont celles écrites dans `mod_preliminaire`. Le mod les reprend (voir leur [fiche](fiche_sortie.md)) ; essais en jeu : [fiche d’essai](fiche_essai.md).

## MR3V

| Caractéristique | Matériel réel | Transport Fever 3 | Justification |
|---|---|---|---|
| Longueur | ≈ 54 m | 54 m | Identique ; attelages hors gabarit pour ne pas écarter les rames |
| Capacité | ≈ 500 voyageurs | 500 | Valeur réelle écrite dans le fichier. **Le jeu en affiche le quart : 125.** Constaté en jeu sur un autre mod de l’utilisateur ; le calcul des coûts du jeu fait la même division (`model_metadata_util.lua`). Répartition égale entre voitures : le détail réel n’est pas publié |
| Vitesse maximale | 110 km/h | 110 km/h | Identique |
| Masse à vide | ≈ 100 t | 100 t | Identique ; partage entre voitures supposé |
| Charge | ≈ 50 t (EL6) | 50 t | Écart entre masse en charge et masse à vide de S005 |
| Puissance | **non publiée** | 1200 kW | Hypothèse : 600 kW par motrice, plage 450 à 900 kW, forme de courbe reprise de l’étude MRV |
| Effort de traction | non publié ; accélération ≈ 1,1 m/s² | 120 kN | Déduit de 1,1 m/s² à vide |
| Accélération au démarrage | ≈ 1,1 m/s² | 1,13 à vide, 0,75 chargée | Résultat calculé, 6 % de masses tournantes, sans résistance à l’avancement |
| Temps de 0 à 110 km/h | non publié | ≈ 46 s à vide, 68 s chargée | Calcul ; à comparer en jeu, où l’accélération peut différer |
| Freinage | ≈ 1,2 m/s² au maximum | 2,5 m/s² | Valeur commune des trains du jeu ; la réduire créerait des distances d’arrêt atypiques. À essayer |
| Captage | Pantographe, caténaire 1 500 V | ELECTRIC_TRAIN | Conforme |
| Conduite | GoA4, sans conducteur | Aucun personnage conducteur | Siège conducteur omis volontairement ; à vérifier en jeu |
| Réversibilité | Cabine à chaque bout | reversible = true | Conforme |
| Composition | M-R-M | Rame indivisible (.mu.lua) | Conforme |
| Disponibilité | lignes 16 et 17 : 2028 annoncé | 2027 | Année unique, car MR3V et MR6V partagent leurs voitures |
| Vitesse de chargement | non publiée | 6 par voiture | Le wiki compte une unité par file de voyageurs : trois portes de 1,65 m, deux files chacune |
| Confort | non chiffrable | 0,5 | Réglage de jeu, sans équivalent réel |
| Bruit | non publié | 35 | Réglage de jeu |
| Prix et entretien | marché global, pas de prix unitaire retenu | calcul automatique (-1) | Cohérent avec les véhicules du jeu |
| Durée de vie | non publiée | 40 ans | Hypothèse |

## MR6V

| Caractéristique | Matériel réel | Transport Fever 3 | Justification |
|---|---|---|---|
| Longueur | ≈ 108 m | 108 m | Identique ; attelages hors gabarit pour ne pas écarter les rames |
| Capacité | ≈ 1 000 voyageurs | 1000 | Valeur réelle écrite dans le fichier. **Le jeu en affiche le quart : 250.** Constaté en jeu sur un autre mod de l’utilisateur ; le calcul des coûts du jeu fait la même division (`model_metadata_util.lua`). Répartition égale entre voitures : le détail réel n’est pas publié |
| Vitesse maximale | 110 km/h | 110 km/h | Identique |
| Masse à vide | ≈ 200 t | 200 t | Identique ; partage entre voitures supposé |
| Charge | ≈ 100 t (EL6) | 100 t | Écart entre masse en charge et masse à vide de S005 |
| Puissance | **non publiée** | 2400 kW | Hypothèse : 600 kW par motrice, plage 450 à 900 kW, forme de courbe reprise de l’étude MRV |
| Effort de traction | non publié ; accélération ≈ 1,1 m/s² | 240 kN | Déduit de 1,1 m/s² à vide |
| Accélération au démarrage | ≈ 1,1 m/s² | 1,13 à vide, 0,75 chargée | Résultat calculé, 6 % de masses tournantes, sans résistance à l’avancement |
| Temps de 0 à 110 km/h | non publié | ≈ 46 s à vide, 68 s chargée | Calcul ; à comparer en jeu, où l’accélération peut différer |
| Freinage | ≈ 1,2 m/s² au maximum | 2,5 m/s² | Valeur commune des trains du jeu ; la réduire créerait des distances d’arrêt atypiques. À essayer |
| Captage | Pantographe, caténaire 1 500 V | ELECTRIC_TRAIN | Conforme |
| Conduite | GoA4, sans conducteur | Aucun personnage conducteur | Siège conducteur omis volontairement ; à vérifier en jeu |
| Réversibilité | Cabine à chaque bout | reversible = true | Conforme |
| Composition | M-R-M-M-R-M | Rame indivisible (.mu.lua) | Conforme ; ordre intermédiaire de la MR6V déduit de S005 |
| Disponibilité | ligne 15 Sud : automne 2027 | 2027 | Année unique, car MR3V et MR6V partagent leurs voitures |
| Vitesse de chargement | non publiée | 6 par voiture | Le wiki compte une unité par file de voyageurs : trois portes de 1,65 m, deux files chacune |
| Confort | non chiffrable | 0,5 | Réglage de jeu, sans équivalent réel |
| Bruit | non publié | 35 | Réglage de jeu |
| Prix et entretien | marché global, pas de prix unitaire retenu | calcul automatique (-1) | Cohérent avec les véhicules du jeu |
| Durée de vie | non publiée | 40 ans | Hypothèse |

## MRV

| Caractéristique | Matériel réel | Transport Fever 3 | Justification |
|---|---|---|---|
| Longueur | 47 m | 46,12 m | Identique ; attelages hors gabarit pour ne pas écarter les rames |
| Capacité | 350 voyageurs | 350 | Valeur réelle écrite dans le fichier. **Le jeu en affiche le quart : 87.** Constaté en jeu sur un autre mod de l’utilisateur ; le calcul des coûts du jeu fait la même division (`model_metadata_util.lua`). Répartition égale entre voitures : le détail réel n’est pas publié |
| Vitesse maximale | 100 km/h en service, 110 technique | 100 km/h | Vitesse de service ; 30,556 m/s pour une variante d’essai |
| Masse à vide | **inconnue** | 78 t | Hypothèse : 78 t, plage 70 à 95 t |
| Charge | inconnue | 24,5 t | 70 kg par voyageur. Le jeu compte souvent 300 kg par place, ce qui alourdirait la rame |
| Puissance | 1 200 à 1 600 kW (étude) | 1300 kW | 650 kW par motrice, milieu bas de la plage |
| Effort de traction | ≈ 128 kN (étude) | 128 kN | Identique |
| Accélération au démarrage | 0,9 m/s² en service | 1,55 à vide, 1,18 chargée | Résultat calculé, 6 % de masses tournantes, sans résistance à l’avancement |
| Temps de 0 à 100 km/h | non publié | ≈ 28 s à vide, 37 s chargée | Calcul ; à comparer en jeu, où l’accélération peut différer |
| Freinage | 0,9 m/s² en service | 2,5 m/s² | Valeur commune des trains du jeu ; la réduire créerait des distances d’arrêt atypiques. À essayer |
| Captage | Troisième rail par-dessous, 1 500 V | ELECTRIC, voies TRAIN et ELECTRIC_TRAIN | Voir ci-dessous |
| Conduite | GoA4, sans conducteur | Aucun personnage conducteur | Siège conducteur omis volontairement ; à vérifier en jeu |
| Réversibilité | Cabine à chaque bout | reversible = true | Conforme |
| Composition | M-R-M | Rame indivisible (.mu.lua) | Conforme |
| Disponibilité | ligne 18 : premier trimestre 2027 | 2027 | Conforme aux prévisions |
| Vitesse de chargement | non publiée | 6 par voiture | Le wiki compte une unité par file de voyageurs : trois portes de 1,65 m, deux files chacune |
| Confort | non chiffrable | 0,5 | Réglage de jeu, sans équivalent réel |
| Bruit | non publié | 35 | Réglage de jeu |
| Prix et entretien | marché global, pas de prix unitaire retenu | calcul automatique (-1) | Cohérent avec les véhicules du jeu |
| Durée de vie | non publiée | 40 ans | Hypothèse |

### Troisième rail : solution retenue

Le jeu ne connaît que deux cas : voie électrifiée ou non. Aucune voie du jeu de base n’a de troisième rail ; `3rd_rail` n’y sert que de filtre de menu. Un mod de voie peut en revanche se déclarer électrifié sans montrer de caténaire.

| Option | Effet | Avis |
|---|---|---|
| A : circulation admise sur `TRAIN` et `ELECTRIC_TRAIN` | La rame ne demande pas de voie électrifiée | **Écartée** le 27 décembre 2026 par l’utilisateur : un train électrique doit exiger une voie électrifiée |
| **B, retenue** : `ELECTRIC_TRAIN` seul | La rame exige une voie électrifiée | Décor juste sur une voie à troisième rail, comme celles du mod `ratp_tracks` (modes lus dans ses fichiers). Sur la voie électrifiée du jeu, un fil inutile reste visible |
| C : ajouter un pantographe | | **Exclu** : il n’existe pas sur la rame réelle |

Fidélité visuelle : frotteurs latéraux modélisés, aucun pantographe. Dans `ratp_tracks`, l’axe du troisième rail est à 1,08 m de l’axe de la voie ; la cote réelle de la ligne 18 n’est pas connue. Énergie non simulée.
