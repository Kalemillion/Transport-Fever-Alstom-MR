# Rapport général : MR3V, MR6V et MRV pour Transport Fever 3

26 décembre 2026.

## L’essentiel

- **Deux trains à modéliser, pas trois.** MR3V et MR6V partagent les mêmes voitures. La MRV est un matériel distinct.
- **Cinq voitures suffisent** : trois pour les MR, deux pour la MRV.
- **Les cotes de flanc sont solides.** Portes, baies et longueurs sont connues à quelques centimètres. Un contrôle sur une photo non utilisée auparavant retrouve les proportions de la remorque MRV, avec 32 mm d’écart quadratique moyen. L’échelle absolue vient des longueurs officielles.
- **Quatre zones restent fragiles** : section transversale, toiture vue de dessus, dessous de caisse, plan des sièges.
- **La MRV roule sans pantographe.** Elle exige une voie électrifiée ; le jeu la refuse ailleurs, vérifié par l’utilisateur.
- **Les extérieurs détaillés sont validés en jeu** (révision 4 du mod d’essai, 27 décembre 2026), à l’arrêt et en marche. Voyageurs vus dans les MR (révision 6). Sons du jeu, aucun logo.
- **Tous les intérieurs sont modélisés** d’après des photos calées : [MR](../modele/interieurs_mr.md), vus en jeu (révision 6), et [MRV](../modele/interieurs_MRV.md), révision 8, vu en jeu à vide et à l’arrêt.

## Les trois rames

| | MR3V | MR6V | MRV |
|---|---|---|---|
| Lignes | 16 et 17 | 15 | 18 |
| Composition | M-R-M | M-R-M-M-R-M | M-R-M |
| Longueur | ≈ 54 m | ≈ 108 m | 47 m |
| Largeur | 2,80 m | 2,80 m | 2,50 m |
| Capacité | ≈ 500 | ≈ 1 000 | 350 |
| Vitesse maximale | 110 km/h | 110 km/h | 100 km/h, 110 technique |
| Captage 1 500 V | pantographe | pantographe | troisième rail |
| Bogies | châssis extérieur | châssis extérieur | Flexx Eco, châssis intérieur |
| Entraxe des portes | 6,00 m | 6,00 m | 4,60 m |
| Masse à vide | ≈ 100 t | ≈ 200 t | **inconnue** |
| Puissance | **inconnue** | **inconnue** | 1,2 à 1,6 MW (étude) |

Sources et indices de confiance : [tableau comparatif](tableau_comparatif.md).

![Compositions](../../plans/png/compositions.webp)

## Méthode

**Phase A, sources.** 46 entrées cataloguées, dont 26 officielles ou techniques. 21 photos libres, 22 images de référence non copiées, 39 vidéos repérées et 10 analysées. Une étude de la ligne 15 Sud, marquée confidentielle, a été écartée sans reprise de ses valeurs.

**Phase B, mesures.** Les dimensions officielles donnent l’échelle. Pour la MR6V, la caméra de la photo P008 a été calculée à partir de l’entraxe des portes. Pour la MRV, le profil de la rame 4004 a été redressé, avec correction de la profondeur du nez. Chaque cote porte une plage et un indice de confiance.

**Phase C, préparation.** Une seule description géométrique alimente la base, 14 planches, trois maquettes à l’échelle 1 et la configuration du jeu. Une correction se propage partout.

**Phase D, contrôle.** Superposition de la maquette MR6V sur sa photo, vérification des proportions de la MRV sur une autre photo, réimport des FBX, lecture de la configuration par un interpréteur Lua, audit des liens et des sources.

![Superposition](../../controle/superposition_MR6V_P008.webp)

## Informations les plus sûres

1. Longueurs, largeurs, capacités, vitesses et tensions, publiées par les organismes.
2. Trois portes par face et par voiture sur les trois rames.
3. Entraxe de 6,00 m sur les MR, officiel ; 4,60 m sur la MRV, mesuré et contrôlé.
4. Type de captage et architecture des bogies, vus sur photo.
5. Rythme des baies, limites de la livrée, signature lumineuse.

## Approximations retenues

| Sujet | Choix | Risque |
|---|---|---|
| Cotes MR3V | Reprises de la MR6V | Faible : mêmes voitures d’après les sources |
| Galbe et face avant | Profil estimé sur vues obliques | Moyen, visible de près |
| Toiture | Positions à 10 ou 40 cm près | Moyen |
| Sièges | Implantation plausible, non comptée | Élevé pour l’intérieur |
| Couleurs | Charte IDFM pour le bleu, le blanc et le gris ; photo pour le reste | Faible à moyen |
| Masse MRV | 78 t | Effet sur l’accélération en jeu seulement |
| Puissance MR | 600 kW par motrice | Même effet |
| Portes | 2,8 s d’ouverture | Faible |

Liste complète : [registre des incertitudes](../qualite/registre_incertitudes.md).

## Contradictions tranchées

- **MRV : 45, 46 ou 47 m.** 47 m retenu, valeur du constructeur à la livraison.
- **Entraxe des portes MRV : 4,95 ou 4,60 m.** L’étude de 2022 ne correspond pas à la rame construite.
- **« MR3V » pour la ligne 18.** Un rapport officiel et des vidéos emploient ce nom au sens de « trois voitures ». Il s’agit de la MRV.
- **Pantographes MR.** Une élévation de 2019 en dessine deux par motrice ; les photos de la MR6V n’en montrent qu’un, sur chacune des quatre motrices.

Reste ouverte : 54 ou 88 places assises dans la MRV.

## Transport Fever 3

Le mod prévu contient cinq voitures et trois rames indivisibles. Les capacités réelles sont écrites dans les fichiers ; le jeu en affiche le quart, comme pour tous ses trains. Un [mod d’essai](../mod/fiche_essai.md) est validé en jeu depuis le 27 décembre 2026. Sa révision 4 porte les extérieurs détaillés : soufflets fermés en courbe, feux justes à toute distance, portes bonnes en gare. Les voyageurs n’ont pas encore été essayés. Les trois rames, MRV comprise, exigent une voie électrifiée ; pour la MRV, une voie à troisième rail venue d’un mod donne le décor juste. Détail dans les [fiches réel et jeu](../mod/fiches_reel_et_jeu.md).

## Niveau de complétude

Voir [l’évaluation](../qualite/evaluation_du_dossier.md). Ces notes portent sur le dossier. Aucun score de fidélité n’est donné, faute de modèle final.

| Rame | Complétude du dossier |
|---|---|
| MR3V | 46 / 100 |
| MR6V | 64 / 100 |
| MRV | 69 / 100 |

La MR3V est basse parce qu’elle n’a presque pas d’images propres. En pratique, la MR6V couvre ses voitures.

## Suite

1. Finir l’essai en jeu : voyageurs, sur une carte avec une ville.
2. Obtenir une vue de toiture, une photo axiale au téléobjectif et un plan des sièges.
3. Demander la fiche peinture de ces rames et le droit d’usage des logos.
4. Modéliser les intérieurs. Les extérieurs des [MR](../modele/modeles_mr_intermediaires.md) et de la [MRV](../modele/modeles_MRV.md) sont faits.

Voir la [feuille de route](roadmap.md).
