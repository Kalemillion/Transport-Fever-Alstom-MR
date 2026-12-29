# Intérieur de la MRV

![Avant, place fauteuil, sièges doubles et appuis, rendus dans Blender](../../maquettes/rendus/MRV_interieur_jpg.webp)

**État au 28 décembre 2026.** Les deux types de voitures MRV ont un intérieur détaillé, dans les mêmes fichiers Blender que leurs extérieurs. Il est exporté dans la révision 8 du [mod d’essai](../mod/fiche_essai.md), contrôlée hors jeu, installée le 28 décembre et vue en jeu le même jour, rame vide et arrêtée : conforme de jour ; capot très clair de nuit.

![Photos à gauche, modèle à droite, mêmes points de vue](../../controle/comparaison_MRV_interieur.webp)

*Photos P011, P012 et P013, licence CC0, redressées de la distorsion de l’objectif.*

## Fichiers

| Fichier | Rôle |
|---|---|
| `scripts/amenagement_mrv.py` | Places assises et voyageurs debout. Sert au modèle, aux plans et au mod |
| `scripts/modele_mrv_interieur.py` | Construit `int_coque`, `int_details`, `int_sieges`, `int_barres`, `int_lumieres` |
| `scripts/entrees/cameras_MRV_interieur.json` | Caméras calées sur P011, P012, P013 et I-19 |
| `scripts/tissu_idfm.py` | Tissu bleu, rouge, vert et prune |
| `scripts/rendu_mr_interieur.py` | Rendus de contrôle ; `envers` peint en rouge les faces vues par l’arrière |

## Places assises

| Voiture | Fixes | Strapontins | Base |
|---|---|---|---|
| Motrice d’extrémité | 18 | 8 | P011, P012, P014, I-19, I-20 |
| Remorque | 16 | 8 | P012, P013 |
| Rame | **52** | **24** | |

Soit 76 places, strapontins compris. Les sources donnent 54 (Wikipédia) et 88 (S029) : l’écart n’est pas expliqué (CX03). Les strapontins sont modélisés repliés, sans voyageur.

La remorque est tenue pour symétrique autour de son centre. Chaque travée a des sièges doubles d’un côté, des appuis verts de l’autre. La motrice porte la place pour fauteuil roulant, côté gauche à l’avant.

## Ce qui est mesuré et ce qui ne l’est pas

| Partie | Statut | Base |
|---|---|---|
| Plafond, bandeaux LED, bandeau noir, soffite | Mesuré, à quelques centimètres | P012, P013 |
| Sièges doubles et simples, strapontins | Mesuré | P011, P013 |
| Appuis verts et console | Mesuré, arrondis simplifiés | P013 |
| Bancs d’about et accoudoirs en anneau | Mesuré | P012 |
| Barres, poignées, suspentes | Mesuré près des appareils ; **positions reprises** dans les autres travées | P011 à P013 |
| Place fauteuil, panneau rouge, pictogramme | Mesuré | I-19, P014 |
| Passage d’intercirculation | Mesuré | P012 |
| Capot et bancs verts de l’avant | Mesuré de loin | I-19, I-20 |
| Habillage autour du pare-brise | **Estimé** | I-20 |
| Dessous du capot : poste de secours | Absent : aucune photo | |
| Boîtiers et poignées des montants non photographiés | **Hypothèse** : repris des montants visibles | P011, P013, P014 |
| Caméras au plafond de la motrice | **Hypothèse** | P013 pour la remorque |

P011 est la moins sûre : les objets proches de l’appareil s’y décalent de 5 à 10 cm, alors que P013 et I-19 s’accordent. Ce sont elles qui sont suivies.

I-19 et I-20 (Alstom, tous droits réservés) ont servi à mesurer. Elles ne sont ni copiées ni reprises.

## Couleurs et tissu

Bleu et rouge sont ceux des MR. Le vert et le prune sont réglés sur P011 à P013 ; le vert est proche du « 06 vert clair » du cahier IDFM (p. 37).

## Sol

Depuis la révision 2, le sol suit le cahier design sol d’IDFM (S035, octobre 2023) :

- deux revêtements mouchetés, clair (NCS S 5502-B) et foncé (NCS S 8502-B), aux teintes déjà retenues pour le MP14 ; motif redessiné, grains de 2 à 6 mm d’après P011, P013 et P014 ;
- clair dans les passages et les plateformes, foncé sous les sièges et à la place fauteuil, coins libres arrondis à 70 mm ;
- symbole fauteuil de 209 × 250 mm, à 300 mm de l’appui rouge, dos vers l’appui ;
- seuils des portes jaunes, rainures conservées.

Les photos de la MRV (P011 à P014) montrent les deux mouchetis et les zones foncées. Elles ne montrent ni seuil entièrement jaune (P014 : un simple liseré) ni symbole : ces deux points viennent de la charte.

Code : `sol_idfm.py` (zones, symbole) et `tissu_idfm.py` (motif, au bas de la planche du tissu).

## Éclairage

Même méthode que les MR, valeurs calculées avec la formule du jeu :

| Zone | Calculé | Charte |
|---|---|---|
| Salle, à 80 cm du sol | 150 lux en moyenne | 150 lux |
| Seuils des portes | 95 lux en moyenne | 75 lux |
| Intercirculations | 147 lux | 150 lux, objectif |
| Teinte | 4 500 K | 4 500 K |
| Ruban signalétique des portes | 410 mm | 400 mm au moins |
| Capot avant, reflet compris | 1,3 au plus | blanc brûlé au-dessus de 1,4 environ |

Sans correction, le bord du capot serait monté à 1,8. La ligne de lumière s’arrête donc plus tôt et une courte rampe éclaire l’avant, comme sur les MR.

### Même aspect jour et nuit

Demande de l’utilisateur du 28 décembre 2026. Le jeu double l’exposition la nuit. Le shader « neige » installé sur cette machine réduit en plus les lampes de véhicules à 60 % le jour. Le mod compense avec deux jeux qui se relaient, de 6 h à 20 h puis de 20 h à 6 h :

- **salle** : toujours son aspect de nuit. Les lampes sont 2,58 fois plus fortes le jour, un compromis entre 2 (jeu d’origine) et 3,33 (jeu avec ce shader) ; l’écart visible reste d’environ 12 % dans les deux cas ;
- **anneau de face, blanc ou rouge** : toujours son aspect de jour, donc deux fois moins fort la nuit ;
- **phares** : ils éclairent la voie devant le train, avec les réglages des trains du jeu (force 3, portée 25 m) ; à l’arrière, deux lampes rouges de 5 m.

Depuis les révisions 13 et 5, lampes et bandeaux ont la même teinte, [1 ; 0,97 ; 0,93] : avec [1 ; 0,727 ; 0,502], l’utilisateur a vu la salle jaune en jeu.

## Volontairement absent

- Écrans allumés : éteints par décision de l’utilisateur. Logos, numéros et pictogrammes sont posés dans le mod depuis la révision 5 (`marques.py`).
- Affichettes et stickers « 18 » vus sur les photos : propres aux journées de présentation.

## Reconstruire

`modele_mrv.py -- motrice`, `remorque`, `raccord`, puis `assemble_mr.py -- MRV` et `reconstruire_mod.py`.
