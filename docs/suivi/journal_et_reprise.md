# Journal des cycles et reprise du travail

## Cycles effectués (26 décembre 2026)

| Cycle | Objet | Résultat |
|---|---|---|
| 1 | Sources officielles d’Alstom, SGP et IDFM | Fiche technique 2020 (S001), livraison de la MRV (S008) |
| 2 | Documents de projet publics et archives | Masses et accélération MR (S005), étude de la ligne 18 (S006, S007) |
| 3 | Photos et vidéos | 21 photos libres, 22 images de référence, 39 vidéos repérées dont 10 analysées |
| 4 | Mesures | Caméra MR6V calculée, profil MRV redressé, bogies, couleurs, spectres |
| 5 | Lacunes ciblées | Pantographe, sièges MRV, longueur MRV, parc livré |
| 6 | Documentation et fichiers du jeu | Formats, exemples, solution du troisième rail |
| 7 | Plans, maquettes, configuration | Produits et contrôlés |
| 8 | Contrôle croisé | Maquette sur photo P008 ; cotes MRV sur photo P020, non utilisée auparavant |
| 9 | Mod d’essai | Maillages, matériaux et icônes écrits et relus ; capacité affichée, feux et couleurs corrigés |
| 10 | Premier essai en jeu (27 décembre) | Mod chargé et validé par l’utilisateur, sauf deux points : soufflets ouverts en courbe, MRV à limiter aux voies électrifiées. Révision 2 faite, vue en jeu le même jour : soufflets et portes bons |
| 11 | Motrice d’extrémité MR détaillée (27 décembre) | Extérieur modélisé et contrôlé dans Blender, pas en jeu. Voir `docs/modele/modele_mr_extremite.md` |
| 12 | Motrice intermédiaire, remorque et raccord MR (27 décembre) | MR3V et MR6V complètes à l’extérieur dans Blender, pas en jeu. Voir `docs/modele/modeles_mr_intermediaires.md` |
| 13 | MRV détaillée, puis passage des deux familles dans les outils du dossier `Trains` (27 décembre) | Révision 3 du mod contrôlée hors jeu, puis installée le même jour. Voir `docs/modele/modeles_MRV.md` et la fiche d’essai |
| 14 | Inspection de la révision 3 en jeu par la Passerelle (27 décembre) | Bonne, sauf l’anneau rouge aux deux bouts dès 60 m (`skipFromLod`) et des stries près des nez. Corrigés dans la révision 4, contrôlée hors jeu, installée le même jour |
| 15 | Essai de la révision 4 en jeu (27 décembre) | Feux, nez, marche, portes en gare et refus de la MRV sur voie non électrifiée : bons selon l’utilisateur ; feux et nez revus par la Passerelle. Restent les voyageurs |
| 16 | Intérieurs des trois voitures MR (27 décembre) | Relevés sur P002, P003 et P004, comparés aux cahiers IDFM fournis par l’utilisateur. Révision 5 du mod contrôlée hors jeu, installée le 27 décembre avec accord, vue bonne en jeu à l’arrêt, sauf la lumière de nuit. Révision 6 : éclairage de la charte et tissu des sièges, installée le 28 décembre avec accord, vue en jeu le même jour avec des voyageurs : bonne, sauf le capot trop blanc de nuit. Révision 7 : reflet du capot corrigé, reprise dans la révision 8. L’utilisateur a renommé le mod `kalemillion_alstom_mr` ; reporté dans `construire_mod.py`. Voir `docs/modele/interieurs_mr.md` |
| 17 | Intérieur de la MRV (28 décembre) | Relevé sur P011 à P014, I-19 et I-20. Révision 8 du mod contrôlée hors jeu, installée le même jour avec accord, vue en jeu rame vide et arrêtée : intérieur conforme, capot de la MRV très clair de nuit. Restent les voyageurs et la salle de nuit. Voir `docs/modele/interieurs_MRV.md` |
| 18 | Séparation pour la sortie (28 décembre) | Deux mods indépendants, sur décision de l’utilisateur : `kalemillion_alstom_mr` (révision 9) et `kalemillion_alstom_mrv` (révision 1). Voir `docs/mod/fiche_sortie.md` |
| 19 | Conformité aux prescriptions IDFM (28 décembre) | À la demande de l’utilisateur : sol (S035) et lumière (S034) des deux mods ; même aspect jour et nuit ; renommages de l’utilisateur repris à la source. Révisions 10 (`kalemillion_alstom_mr6v`) et 2 (`kalemillion_alstom_mrv`) |
| 20 | Sons de la MRV (28 décembre) | Vidéo V011 fournie par l’utilisateur : vitesse étalonnée, boucles, portes et simulateur dans `sons`. À juger à l’oreille avant tout ajout au mod |
| 21 | Sons dans les deux mods (28 décembre) | Décision de l’utilisateur : intégrer avant la sortie, mêmes pistes pour les MR. Révisions 11 et 3, `sons_mod.py` ; crissement tiré du vrai (`crissement.py`), avertisseur retiré. Contrôlées hors jeu, installées le jour même, pas encore entendues en jeu |
| 22 | Niveaux de détail (29 décembre) | Guide du wiki TF3 indiqué par l’utilisateur : trois niveaux, triangles divisés par quatre ou plus, une passe de dessin au loin. Révisions 12 et 4, contrôlées hors jeu, comparées dans Blender, installées le 29 décembre, pas encore vues en jeu. Piège : sans verrou sur les limites de couleur, la bande blanche disparaissait au niveau moyen (`LIBRES`, `garde=1` dans `alleger_rames.py`) |
| 23 | Vues en jeu des révisions 12 et 4 (29 décembre) | De jour et de nuit par la Passerelle : bonnes, sauf fenêtres lointaines trop claires la nuit et joint toit/nez des MR ouvert en vue rasante. Révisions 13 et 5 corrigées et contrôlées hors jeu, pas encore installées. Sons pas encore jugés |
| 24 | Demandes de l’utilisateur (29 décembre) | Toujours révisions 13 et 5 : vrai 4 500 K, signaux de portes calés, quatre niveaux de détail, logos et pictogrammes, écrans éteints, couleur au choix du joueur, descriptions en 13 langues. Icônes refaites au Model Editor, sans dérogation : un premier jeu fait dans Blender a été écarté. L’éditeur a révélé quatre textures du jeu de base mal appelées (il faut `::/`), corrigées. Contrôlé hors jeu, installé à 11 h 51 avec accord |
| 25 | Révisions 13 et 5 vues en jeu | De l’extérieur, jour et nuit : couleur du joueur, lumière, logos, toit et niveaux bons. Défaut : rame éteinte d’un coup au-delà de 400 m ; corrigé dans les révisions 14 et 6 (fenêtres et anneau au dernier niveau). Même révisions : couleur du joueur qui se perdait (rouge infime négatif donné par le jeu) corrigée par un script, sons +8 dB et portées doublées, sons de portes lus à la vitesse de simulation, usure selon l’âge du train, à la demande de l’utilisateur. Contrôlées hors jeu, installées le 29 décembre à 13 h 19 avec accord ; MR6V vue en jeu, usure et fenêtres au loin bonnes |
| 26 | Demande de l’utilisateur (29 décembre) | Révisions 15 et 7 : plus de traction et moins d’ambiance à haute vitesse. Raies du moteur isolées du roulement. Contrôlées hors jeu, installées le 29 décembre à 14 h 02 avec accord ; jugées bonnes, sauf un bruit suraigu |
| 27 | Demande de l’utilisateur (29 décembre) | Révisions 16 et 8, pour publication : bruit suraigu retiré, soufflets salissables, couleurs justes aux graphismes minimum, reconstruction complète. Contrôlées hors jeu, installées le 29 décembre à 15 h 33 avec accord |
| 28 | Demande de l’utilisateur (29 décembre) | Révisions 17 et 9 : caméra avant placée devant la vitre. Contrôlées hors jeu, installées le 29 décembre à 15 h 37 avec accord |
| 29 | Question de l’utilisateur (29 décembre) | Révisions 18 et 10 : étanchéité essayée par lancer de rayons, trois défauts fermés (milieu des portes, seuil du soufflet, joint du nez) ; lumière de salle calculée sur la rame entière, régulière. Contrôlées hors jeu, installées le 29 décembre à 16 h 12 avec accord |
| 30 | Demande de l’utilisateur (29 décembre) | Version Transport Fever 2 des deux mods (`exporte_tf2.py`) : soufflets souples et sons de la rame compris. Contrôlée hors jeu, installée dans TF2 à 16 h 21 avec accord ; vue en jeu ensuite : soufflets, lumières, portes et logos à corriger |
| 31 | Retours de l’utilisateur en jeu (29 décembre) | Révisions 19 et 11, et version 1 pour TF2 : son au-delà de 70 km/h, portes, voyant orange ; soufflets TF2 en tranches, lumières, logos. Installées vers 17 h 32 avec accord, pas encore vues en jeu |
| 32 | Retours et décision de l’utilisateur (29 décembre) | Révision 20, et version 2 pour TF2 : les trois rames réunies dans `kalemillion_alstom_mr` ; son du moteur plafonné et moins électrique ; bandes LED de face sans halo. Installées à 18 h 34 avec accord, pas encore vues en jeu |
| 33 | Demande de l’utilisateur (29 décembre) | Révision 21, et version 3 pour TF2 : descriptions de boutique réécrites en 13 langues, page mod.io TF3 en anglais, français et allemand, retouches de l’utilisateur reprises. Installées à 20 h 57 avec accord, pas encore vues en jeu |

| 34 | Publication par l’utilisateur (29 décembre) | Révision 21 publiée sur mod.io sous le numéro 1 : TF3 6635409, TF2 6635373. Dossier rangé dans un dépôt neuf (dossiers et scripts renommés), modèle 3D exporté dans `modele_3d` ; le mod reconstruit depuis ce dépôt est identique à celui publié |

## Décision sur les droits (28 décembre 2026)

L’auteur a décidé de ne plus attendre d’accord pour les logos et le motif du tissu. Un titulaire qui y voit un problème peut le contacter : il coopérera.

- Logos et tissu peuvent donc être reproduits dans le mod. Cela ne vaut pas autorisation des titulaires.
- La publication reste l’acte de l’utilisateur.
- Inchangé : aucune photo intégrée aux textures, aucune image officielle copiée, aucun document confidentiel, aucune restriction d’accès contournée.

## Corrections importantes en cours de route

- **Entraxe des portes MRV** : 4,95 m (étude), puis 4,72 m (premier calcul), enfin 4,60 m après correction de la profondeur du nez. Le contrôle sur P020 donne 4,55 m.
- **Étude de la ligne 15 Sud** : trouvée en ligne, puis écartée à cause de sa mention de confidentialité. Ses valeurs ont été retirées et remplacées par des mesures ou des hypothèses signalées.
- **Nez MR** : redessiné après superposition, il était trop en retrait.
- **Pantographe** : position d’abord supposée, ensuite mesurée sur P008.
- **Capacité affichée** : le dossier annonçait 500 voyageurs au dépôt ; le jeu affiche le quart de la valeur écrite.
- **Feux rouges** : événement `back_backward_parts`, et non `front_backward_parts`.
- **Vues lointaines des maquettes** : un vantail sur deux était orienté vers l’intérieur.
- **Troisième rail** : le dossier jugeait faux le décor d’une MRV limitée aux voies électrifiées ; des voies à troisième rail existent en mod.
- **Classes de fiabilité** : réalignées sur celles du § 6.
- **Pantographes des voitures 3 et 4 de la MR6V** : placés au mauvais bout. P005 et P007 les montrent à l’about tourné vers la remorque. Données, plans et maquettes corrigés ; le mod d’essai révision 2 garde l’ancienne position.
- **Nez, attelage et bogies de la MRV** : tirés d’une seule vue de profil, faux de 0,13 à 0,45 m pour le nez, l’attelage et l’empattement. Remplacés par la mesure sur trois photos (M08, CX15).
- **Surfaces à 1 mm l’une de l’autre** : 247 cas dans les modèles détaillés, invisibles dans Blender mais qui scintilleraient en jeu. Règle retenue : 3 mm au moins.
- **Sièges des MR** : 22 par voiture dans les premières maquettes, sans mesure. Les photos calées en donnent 29 ou 30.
- **Dessous de la motrice MR** : supposé symétrique ; les photos montrent deux côtés différents.
- **Bouts de la MRV** : le premier intérieur lisait les bouts et les baies de la MR. Vu en rendu, corrigé.
- **Panneau rouge de la place fauteuil** : tourné à l’envers, visible dans Blender mais pas dans le jeu. Toujours relire le mod exporté et lancer le rendu `envers`.
- **Tissu des sièges** : traits simplifiés au premier essai, alors que le MI20 avait déjà le dessin exact, tiré de la même charte. Regarder les autres trains de `Trains/` avant de refaire un élément commun.

## Reprendre sans tout refaire

1. Ajouter une source dans `outils/mod/donnees.py`, une photo dans `medias.py`, une cote dans `geometrie.py`.
2. Lancer `python tout_generer.py` avec un Python disposant de `openpyxl`, `Pillow`, `resvg_py`, `lupa`, `numpy`, `scipy`.
3. Ajouter `--blender` pour refaire les maquettes. `python reconstruire_mod.py T` refait le mod.
4. Lire `docs/qualite/audit.md`.

Un nouveau passage de recherche n’est utile que si une ligne ouvre, si une photo de MR3V paraît ou si un document officiel sort. Les sources accessibles aujourd’hui se répètent.
