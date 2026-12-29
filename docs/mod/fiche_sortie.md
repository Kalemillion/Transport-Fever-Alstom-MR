# Fiche de sortie : un seul mod pour les MR3V, MR6V et MRV

Le 29 décembre 2026, l'utilisateur a décidé de réunir les trois rames (« C'est décidé, les 3 MR fusionnent »). Elles étaient séparées en deux mods depuis le 28 décembre.

| | Transport Fever 3 | Transport Fever 2 |
|---|---|---|
| Dossier | `kalemillion_alstom_mr` | `kalemillion_alstom_mr_1` |
| Version | révision 21, publiée sous le numéro 1 (mod.io 6635409) | version 3, publiée (mod.io 6635373) |
| Nom affiché | Alstom Metropolis MR | Alstom Metropolis MR |
| Rames | MR3V, MR6V et MRV, dans le groupe « Metropolis MR » | les mêmes |
| Disponibles | à partir de 2027 | à partir de 2027 |

`kalemillion_alstom_mrv` disparaît. **TF3 : les MRV déjà achetées sont à racheter**, car leur identifiant contient celui de l'ancien mod ; les MR3V et MR6V ne changent pas. TF2 : les chemins sont inchangés, les rames achetées devraient rester (non essayé). L'identifiant ne doit plus changer.

## Révision 21 et version 3 : textes

Demande de l'utilisateur du 29 décembre 2026 : nouvelles descriptions, les précédentes étant « un peu nulles ». Textes et images publiés, tels que l'utilisateur les a laissés : [publication](../../publication/).

- Boutique du jeu : 13 langues, une idée par rame, sans statistiques ni chiffres (règle de l’utilisateur). Le français des trois rames est de l’utilisateur ; les autres langues le traduisent. mod.io TF3 : anglais, français, allemand seulement. Fiche du mod TF2 (`mod.lua`) et sa page : 13 langues.
- Retouches de l'utilisateur dans l'installé, reprises à la source : couvertures 0, 1 et 2, nom « MRV », et pour TF2 `image_00.tga`, `modio_preview.jpg` (rangés dans `publication/tf2`), étiquette unique et `minorVersion` 0. Le numéro « version 3 » ne sert donc qu'aux archives.
- Rien d'autre ne change. Contrôles hors du jeu sans échec. Installées le 29 décembre à 20 h 57 avec accord, jeux fermés : 603 fichiers pour TF3, 815 pour TF2, 0 différent ; anciennes versions à la Corbeille. Publiées ensuite par l'utilisateur sur mod.io.

## Révision 20 et version 2 : retours de l'utilisateur et fusion

Construites le 29 décembre 2026 après essai en jeu des révisions 19 et 11, installées le même jour à 18 h 34 avec accord, jeux fermés : 603 fichiers pour TF3, 814 pour TF2, 0 différent. Les quatre anciens dossiers sont à la Corbeille. Pas encore vues en jeu.

- **Son du moteur** « trop électrique », « aigu gênant au-delà de 70 » : les boucles recomposées pour la haute vitesse sont abandonnées. Au-dessus de 42 km/h suivis, une seule prise réelle tient jusqu'au maximum. Hauteur plafonnée : 675 Hz à 70 km/h, 700 Hz au plus. Notes pures : 12 % de l'énergie au lieu de 59 (traction), 30 au lieu de 51 (freinage).
- **Bandes LED de face** : l'écran sature au blanc à 0,87, tout l'excédent part en halo. TF3 : blanc 1,45 → 0,85, rouge 1,7 → 1,05, la nuit 0,36 et 0,44 (exposition doublée). TF2 : blanc 3,6 → 0,8, rouge 4,2 → 1. Ces rames n'ont pas de girouette ; leurs écrans sont éteints.
- **Fusion** : un seul script de couleur, textes réunis en quatre langues, quatre images (deux des MR, deux de la MRV, celles de l'utilisateur).

3 075 contrôles réussis pour TF3 et 8 635 pour TF2, aucun échec. Archives : `kalemillion_alstom_mr_revision20.zip`, `kalemillion_alstom_mr_1_tf2_version2.zip`.

## Ce qui change dans les révisions 13 et 5 : corrections après essai en jeu

Révisions 12 et 4 vues en jeu le 29 décembre 2026, partie en pause, avec une MR6V et une MRV, de jour et de nuit : [jour](../../controle/jeu_revision12_jour.webp), [nuit](../../controle/jeu_revision12_nuit.webp), [salle](../../controle/jeu_revision12_salle.webp).

- **Bon** : aucun saut visible de jour ; sol, lumière de salle, anneaux blanc et rouge, phares ; aucune erreur de ces mods dans le journal du jeu.
- **Corrigé, fenêtres lointaines la nuit** : presque blanches, bien plus claires que la salle vue de près. Niveau ramené de [0,22 ; 0,20 ; 0,17] à [0,062 ; 0,047 ; 0,033], calculé pour donner la clarté du pare-brise vu de près.
- **Corrigé, joint entre toit et nez des MR** : une vue rasante montrait les sièges par la fente. Une cloison noire la ferme (`gorge()` dans `modele_mr_extremite.py`).
- **Distances** : dans les réglages de cette partie, le passage du premier au deuxième niveau se fait entre 90 et 180 m, pas à 80 m.
- **Corrigé dans les révisions 14 et 6** : au-delà de 400 m, les fenêtres et l’anneau s’éteignaient la nuit, pour tenir en une passe de dessin.

## Révisions 19 et 11 : retours de l'utilisateur

Installées le 29 décembre 2026 vers 17 h 32 avec accord, jeu fermé, 342 et 273 fichiers, 0 différent ; révisions 18 et 10 à la Corbeille. Vues en jeu ensuite : son et bandes LED à reprendre (révision 20). L'utilisateur a vu les révisions 18 et 10 en jeu : bonnes, sauf trois points, corrigés ici.

- **Son au-delà de 70 km/h** « beaucoup trop électrique » : 88 % de l'énergie tenait dans des notes presque pures (pointes de 37 dB) ; il en reste environ 35 % (14 à 17 dB), comme aux vitesses plus basses, jugées bonnes.
- **Portes muettes dès que le temps est accéléré.**
- **Voyant orange des MR centré sur la porte** (42 cm de décalage) ; celui de la MRV l'était déjà.

- Couvertures et résumés refaits par l'utilisateur dans les mods installés (16 h 13 à 16 h 24) : repris à la source, deux images par mod.

2 180 et 905 contrôles réussis, aucun échec. Archives : `kalemillion_alstom_mr_revision19.zip`, `kalemillion_alstom_mrv_revision11.zip`, `kalemillion_alstom_mr_1_tf2_version1.zip`, `kalemillion_alstom_mrv_1_tf2_version1.zip`.

## Version Transport Fever 2

Demandée par l'utilisateur le 29 décembre 2026, tirée des révisions 18 et 10 par `exporte_tf2.py`, installée le même jour à 16 h 21 dans le `staging_area` de TF2 : `kalemillion_alstom_mr_1` (315 fichiers) et `kalemillion_alstom_mrv_1` (252), 0 différent. Vue dans TF2 par l'utilisateur le même jour : soufflets détachés en courbe, éclairage éblouissant, son de fermeture rejoué au retour d'un menu, logos rongés.

**Version 1, installée le 29 décembre 2026 vers 17 h 32 (475 et 348 fichiers, 0 différent), pas encore vue en jeu :**

- Soufflets en tranches (8, 5 puis 3 par moitié), chacune posée sur la voie entre les deux voitures. Avant, TF2 déplaçait tout le soufflet avec l'os de la voiture voisine. Calcul en courbe de 60 et 100 m, en entrée de courbe et en S : décalage de 38 mm au plus entre tranches de près, toujours couvert ; rendu hors jeu fermé des deux côtés.
- Anneau blanc de 17 à 3,6, feux rouges de 20 à 4,2, dalles de 5,7 à 4. Matières de la salle éclaircies de moitié : TF2 n'a pas de lampe.
- Portes : muettes en marche, en accéléré, et pendant la seconde qui suit une interruption. Le jeu recrée la source au retour d'un menu et croit que les portes viennent de fermer (déduit du programme et des sons d'origine, non prouvé).
- Logos et numéros en transparence douce, comme sur le MI20, au lieu du découpage net. Les traits fins restent en pointillé de loin si l'anticrénelage du jeu est coupé, ce qui est le cas chez l'utilisateur (`numSamples = 0`).

Version 0 :

- Pareil qu'en TF3 : formes, quatre niveaux, portes animées, bande bleue colorable, usure, textes en 13 langues, sons de la rame (traction, freinage, roulement, portes à la vitesse de simulation).
- Soufflets souples (version 0, abandonnés), avec les os que TF2 emploie pour ses chevaux. Calcul : 2 mm d'écart au plus au joint en courbe de 60 m, contre 215 mm s'ils étaient rigides. Aucun train de TF2 examiné n'assemble os et bogies fictifs de cette façon : premier point à regarder en jeu.
- Différences : TF2 n'a ni lampes ni heures, donc une seule intensité des surfaces lumineuses et pas de fenêtres éclairées au loin ; les soufflets ne se salissent pas ; pas de script de couleur (défaut propre à TF3).
- TF2 demande une caténaire pour tout train électrique, MRV comprise.
- Contrôles hors du jeu : `controle_tf2.py`, 8 534 réussis, aucun échec ; `Trains/outils/controle/tf2.py` ne signale que la caméra et les mailles à os, clés absentes des quatre trains qui lui servent de repère.
- Archives : `kalemillion_alstom_mr_1_tf2_version0.zip` et `kalemillion_alstom_mrv_1_tf2_version0.zip`.

## Révisions 18 et 10 : étanchéité et lumière essayées

Installées le 29 décembre 2026 à 16 h 12 avec accord, jeu fermé, 341 et 272 fichiers, 0 différent ; pas encore vues en jeu. L'utilisateur avait remplacé les deux couvertures dans les mods installés : reprises à la source (`sortie/mr/0.png`, `sortie/mrv/0.png`) et dans les archives, ne pas les refaire. Essai fait hors du jeu à la demande de l'utilisateur (`etancheite.py`) : 400 000 rayons tirés de la salle et 400 000 du dehors, par voiture, aux deux premiers niveaux de détail, portes fermées et rame droite. Trois défauts, anciens, corrigés à la source (`bords` et `fermetures` dans `construire_mod.py`) :

- **Milieu des portes, vu de la salle** : le caoutchouc n'avait de face que vers le dehors, et 3 cm de jour passaient sur toute la hauteur, à toutes les portes. Fermé ; il reste au plus 3 mm, vu en biais, vers le haut.
- **Sol, au seuil du soufflet avant** des motrices intermédiaires et des remorques : 3 cm ouverts sur la voie. Fermé.
- **Joint du nez, vu du dehors** : le rebord de la doublure intérieure dépassait de quelques millimètres. Retiré.

Après correction, de près : 0,02 à 0,04 % des rayons sortent de la salle (0,07 à 0,1 % avant), dispersés, sans ligne ouverte. Au deuxième niveau (40 à 120 m), le plafond de la MRV garde des fentes de simplification (0,26 à 0,38 %), qui ne donnent que vers le dedans du toit et ne se voient pas du dehors.

**Lumière de la salle**, calculée avec la formule du jeu sur la rame entière : de 0,95 à 1,14 sur la MR6V, de 0,94 à 1,15 sur la MRV. Aucune zone sombre, intercirculations comprises. Le calcul ne tient pas compte des ombres.

Contrôles : 2 179 et 904 réussis, aucun échec. Archives : `kalemillion_alstom_mr_revision18.zip` et `kalemillion_alstom_mrv_revision10.zip`.

## Révisions 17 et 9 : version de publication, caméra devant la vitre

Installées le 29 décembre 2026 à 15 h 37, pas encore vues en jeu. Demande de l'utilisateur : la caméra avant, qui était à environ 0,85 m derrière le pare-brise, est maintenant devant la face, au centre, à 2,60 m du rail. Rien d'autre ne change par rapport aux révisions 16 et 8. Contrôles hors du jeu : 2 179 et 904 réussis, aucun échec, dont le champ libre de cette caméra. Archives : `kalemillion_alstom_mr_revision17.zip` et `kalemillion_alstom_mrv_revision9.zip`.

## Révisions 16 et 8 : son, soufflets, graphismes minimum

Installées le 29 décembre 2026 à 15 h 33, pas encore vues en jeu. Reconstruites en entier depuis les modèles Blender le 29 décembre 2026. Archives : `kalemillion_alstom_mr_revision16.zip` et `kalemillion_alstom_mrv_revision8.zip`.

- **Bruit suraigu au-delà de 70 km/h** (signalé par l'utilisateur dans les révisions 15 et 7 ; il a jugé bon le reste) : une seule raie du moteur, à 33 Hz par km/h, portait presque tout le son, soit 2 300 à 3 600 Hz. Deux raies plus graves, mesurées aussi, le portent maintenant. Au-dessus de 1 950 Hz, le son revient au niveau des révisions 14 et 6 ; la traction garde son avance sur l'ambiance.
- **Toit entre deux voitures** resté propre et bleuté sur une MR6V usée (vu en jeu, révision 15) : les soufflets se salissent maintenant avec l'âge. [Aperçu hors du jeu](../../controle/soufflets_salis_revision16.webp).
- **Mauvaises couleurs aux graphismes minimum** (signalé par l'utilisateur, [vu en jeu, révision 15](../../controle/jeu_revision15_graphismes_minimum.webp)) : le jeu divise alors les textures par quatre, et les colonnes de la palette (8 pixels) se mélangeaient deux par deux : 47 couleurs fausses sur 54. Palette et bandes de caisse passent à 2 048 pixels ; aucune couleur ne change plus, même divisées par huit. Chaque mod pèse 12,6 Mo de plus.

Contrôles hors du jeu : 2 159 et 886 réussis, aucun échec. Restent 7 et 8 petites surfaces confondues ; aucune ne se voyait sur le nez de la MR6V en jeu.

## Révisions 15 et 7 : la traction domine à haute vitesse

Installées le 29 décembre 2026 à 14 h 02. Entendues en jeu par l'utilisateur : bonnes, sauf un bruit suraigu, corrigé dans les révisions 16 et 8. Demande de l'utilisateur : plus de traction, moins d'ambiance à haute vitesse. Au-dessus de 72 km/h, la boucle « moteur » enregistrée à bord n'était presque que du roulement. Les raies du moteur (multiples de 16,5 Hz par km/h) en sont isolées et remontées, le roulement baisse d'environ 7 dB à 80 km/h et plus, et la traction reste plus forte à vitesse stable. De 70 à 100 km/h, elle passe de 7 dB dessous à 5 à 7 dB au-dessus de l'ambiance à vitesse stable, et 8 à 10 dB au-dessus à pleine puissance. Écoute avant puis après : `sons_mrv/ecoute`. Contrôles hors du jeu : 2 155 et 882 réussis, aucun échec.

## Révisions 14 et 6 : la rame reste éclairée au loin

Vu en jeu le 29 décembre 2026 sur la MR6V (`controle/jeu_revision14_mr6v.jpg`) : usure visible, fenêtres allumées à 600 m la nuit.

Révisions 13 et 5 vues en jeu le 29 décembre 2026, partie en pause, une MR6V verte et une MRV brune, de l’extérieur : [jour](../../controle/jeu_revision13_jour.webp), [nuit](../../controle/jeu_revision13_nuit.webp), [niveaux](../../controle/jeu_revision13_niveaux.webp), [toit et logos](../../controle/jeu_revision13_toit_logos.webp). Bons : couleur du joueur, lumière blanche, logos, joint du toit, fenêtres à 240 m la nuit.

Un défaut : au-delà de 400 m, fenêtres et anneau s’éteignaient d’un coup ([vue à 650 m](../../controle/jeu_revision13_650m.webp)). Le dernier niveau les porte maintenant : un rectangle par fenêtre, 8 cm devant la caisse simplifiée ([dessin](../../controle/dernier_niveau_revision14.webp)). Triangles de ce niveau, feux de jour et de nuit compris : MR3V 3 238, MR6V 4 720, MRV 3 260. Il demande une à trois passes de dessin de plus au lieu d’une seule, écart voulu au guide du wiki. 

Aussi dans ces révisions, après les remarques de l’utilisateur en jeu :

- **Couleur qui revenait au bleu d’origine.** Pour certains bleus, verts et turquoises, le sélecteur du jeu donne un rouge infime mais négatif (−0,000000002), et un rouge négatif veut dire « pas de couleur ». Un petit script du mod (`couleur_mod.py`) écrit 0,002 à la place, pour ses rames seulement, sans rien enregistrer dans la partie. Correction essayée en direct sur les deux rames : la couleur choisie s’affiche ([avant, après](../../controle/couleur_avant_apres_script.webp)). Le jeu renvoie parfois l’ancienne valeur de lui-même, sans doute par une fenêtre ouverte (cause non prouvée) ; le script relit donc à chaque image les rames déjà corrigées. Cette relecture n’a pas été vue en jeu.
- **Volume** jugé « largement trop faible » : sons montés de 8 dB avec un limiteur, portées doublées (40 m, 20 m pour la ventilation et les portes, 30 m pour les joints). À juger à l’oreille.
- **Portes et vitesse de simulation** : ouverture et fermeture sont lues à la vitesse du jeu (deux fois plus vite en ×2), donc aussi longues que le mouvement ; un peu moins fortes en accéléré. Le ton monte avec la vitesse. Fonction standard du jeu, pas encore entendue.
- **Usure** : le train n'en montrait aucune, la saleté et la rouille étaient réglées à zéro. Il se salit maintenant avec l'âge, comme les trains du jeu : propre à neuf, bas de caisse gris, coulures et toit taché à mi-vie, film partout en fin de vie. Aperçus calculés hors du jeu : `controle/usure_revision_mr.jpg` et `usure_revision_mrv.jpg`. Pas encore vu en jeu. L'intérieur, les vitres et les logos restent propres.
- **Usure comparée aux quatre métros du jeu** (`usure_compare.py`, part visible des flancs salie à 25, 50, 75 et 100 % d'âge) : MR6V 8, 24, 75, 100 % ; MRV 1, 17, 76, 100 % ; M 300 2, 20, 64, 99 % ; Changchun 3000 2, 15, 47, 100 % ; Vityaz-M 2, 10, 34, 66 % ; K4000 1, 5, 17, 45 %. Nos rames sont donc un peu plus sales que le plus sale des quatre, surtout vers 75 %, avec une poussière plus claire. Réglage gardé : décision de l'utilisateur, 29 décembre 2026.

Contrôles hors du jeu : 2 154 et 881 réussis, aucun échec. **Révisions pas encore installées.**

## Aussi dans les révisions 13 et 5 : demandes de l’utilisateur du 29 décembre

| Triangles, rame entière | 0–40 m | 40–120 m | 120–400 m | 400–1 600 m | Plafond de près |
|---|---|---|---|---|---|
| MR3V | 160 894 | 104 615 | 25 673 | 2 434 | 200 000 |
| MR6V | 296 404 | 192 798 | 46 912 | 3 772 | 300 000 |
| MRV | 143 815 | 91 774 | 24 714 | 2 264 | 200 000 |

- **Quatre niveaux**, plafonds fixés par l’utilisateur : ils remplacent les trois niveaux des révisions 12 et 4. Petits décors (vis, voyants, plaquettes) dessinés dans une image. Vitres transparentes et salle jusqu’à 120 m.
- **Lumière** : les lampes paraissaient jaunes. Le jeu attend une teinte proche du blanc pour 4 500 K : [1 ; 0,97 ; 0,93].
- **Portes** : le signal d’ouverture dure exactement l’ouverture (2,8 s) ; celui de fermeture part 1 s avant le mouvement et s’arrête quand les portes sont closes (4,05 s).
- **Logos, numéros et pictogrammes** tirés de `Trains/commun`. Écrans présents mais éteints : aucun plan de ligne à dessiner.
- **Couleur au choix du joueur** : seule la bande bleue change (`teinte.dds`). Sans choix, bleu d’origine. Logos, soufflets, salle et bogies gardent leur teinte. Ni saleté ni rouille.
- **Icônes et images de boutique** faites par le Model Editor du jeu : [planche](../../controle/icones_model_editor.webp). Méthode dans `scripts/icones.py`.
- **Descriptions de la boutique** réécrites dans le style du jeu, dans ses 13 langues (`DESC` dans `textes_sortie.py`). Traductions pas relues par des locuteurs.

Contrôles hors du jeu : 2 060 réussis pour les MR, 829 pour la MRV, aucun échec. Restent 7 et 9 surfaces confondues jugées graves, aux deux niveaux proches. Images des niveaux dans Blender : [MR6V](../../controle/niveaux_revision13_mr6v.webp), [MRV](../../controle/niveaux_revision5_mrv.webp). Le Model Editor charge les cinq voitures sans erreur ; la couleur y a été essayée sur la MRV (rouge) : bonne. Vu en jeu de l’extérieur le 29 décembre (section précédente).

## Ce qui avait changé dans les révisions 12 et 4 : le guide du wiki TF3

Source : pages [Best Practices](https://wiki.transportfever3.com/doku.php?id=modding:general:bestpractice) et [Guidelines](https://wiki.transportfever3.com/doku.php?id=modding:general:guidelines), lues en entier le 29 décembre 2026.

| Rame entière | Avant : 0–25 m | 60–150 m | 400 m et plus | Maintenant : 0–80 m | 80–400 m | 400 m et plus |
|---|---|---|---|---|---|---|
| MR3V | 162 544 | 88 447 | 10 074 | 138 557 | 25 722 | 2 434 |
| MR6V | 300 708 | 172 042 | 11 412 | 256 280 | 46 956 | 3 772 |
| MRV | 132 035 | 72 042 | 9 024 | 113 485 | 24 523 | 2 264 |

- **Trois niveaux** au lieu de cinq. Par voiture : 31 000 à 50 000 triangles, puis 7 000 à 9 300, puis 990 au plus.
- **Passes de dessin** par voiture : 28 à 36 de près, 4 à 7 ensuite, une seule au-delà de 400 m.
- **Vitres transparentes et salle jusqu’à 80 m seulement.** Plus loin la voiture est opaque ; la nuit, une nappe lumineuse éclaire ses fenêtres. Niveau corrigé dans les révisions 13 et 5.
- **Feux de face** : plus d’anneau allumé au-delà de 400 m, comme sur les trains du jeu.
- **Boîte englobante** : elle contient maintenant la portée des lumières.
- Déjà conformes : sons (48 kHz, 16 bits), noms de fichiers, couverture, vitres (7 passes, 9 admises), portée des phares (25 m, 32 admis).
- Conseil non suivi : patine de base. La teinte au choix du joueur est faite depuis les révisions 13 et 5.

Ces règles sont vérifiées à chaque reconstruction par `controle_mod.py`. Vues avant et après comparées dans Blender : [comparaison](../../controle/niveaux_revision12.webp).

## Correction du 28 décembre, même numéros de révision

Après l'installation, l'utilisateur a renommé le mod des MR en `kalemillion_alstom_mr` et les dossiers en `train/mr` et `train/mrv`. Les fiches des voitures cherchaient encore les sons et le groupe de la boutique aux anciens endroits : **aucun son en jeu**. Les noms sont repris dans le générateur, et le contrôle vérifie maintenant que chaque fichier cité existe. Les rames achetées sous les anciens noms sont à racheter.

## Ce qui change dans les révisions 11 et 3

- **Sons propres** : traction, freinage électrique, fin de freinage, roulement, ventilation, joints et portes, tirés d'une vidéo de la ligne 18 (V011, GPEx-Explorer, tous droits réservés, crédité dans la fiche du mod). Aucun autre mod n'est nécessaire.
- **MR3V et MR6V** : mêmes sons que la MRV, par décision de l'utilisateur, faute d'enregistrement de ces rames. La fiche du mod le dit.
- **Crissement en courbe retiré le 29 décembre** : l'utilisateur a supprimé le son des mods installés. Il reste dans le projet (`CRISSE` dans `sons_mod.py`). Il avait été fait à partir du vrai : trois paires de sons de roue isolées dans l'enregistrement. Volume choisi, bien plus fort que le vrai entendu à bord.
- **Avertisseur retiré** : le jeu le jouait à chaque départ, et aucun ne s'entend aux départs de la vidéo.
- Contrôlé hors du jeu seulement : ni entendu, ni essayé en jeu. Détail : [guide sonore](guide_sonore.md).

## Ce qui change dans les révisions 10 et 2

- **Sol** conforme au cahier IDFM : deux gris mouchetés, zones foncées, symbole fauteuil, seuils jaunes.
- **Lumière** conforme : 4 500 K, 150 lux dans la salle, 147 dans les intercirculations, ruban de porte de la MRV porté à 410 mm.
- **Même aspect jour et nuit** : salle toujours comme la nuit, anneau de face toujours comme le jour ; phares portés à 25 m, lampes rouges à l’arrière.
- **Noms, identifiant et dossiers** choisis par l’utilisateur dans le mod installé repris à la source : `kalemillion_alstom_mr6v`, chemin `vehicle/train/mr6v`, groupe `voiture_mr6v`.
- **Deux oublis de ce renommage corrigés** : la MR3V renvoyait encore à l’ancien identifiant pour se ranger avec la MR6V, et le nom des voitures MR passait par une clé de traduction absente ; il est maintenant écrit tel quel, « MR6V », car c’est un nom propre.
- **Groupe de la boutique** nommé « MR », par une fiche de menu jamais vendue (`metropolis.mdl`). Les rames gardent leurs noms, MR6V et MR3V. À voir en jeu.

Détail : [MR](../modele/interieurs_mr.md), [MRV](../modele/interieurs_MRV.md).

## Ce qui change depuis la révision 8

- **Deux mods** au lieu d’un. Le dossier `kalemillion_gpe_essai` disparaît.
- **Les MR3V et MR6V achetées avant le renommage en `kalemillion_alstom_mr6v` sont à racheter.** **Les MRV déjà achetées sont à racheter**, car elles changent de mod.
- **Capot de la MRV** moins clair de nuit : rampe avant réduite de 1,8 à 1,3.
- **Année 2027** rétablie. Pendant les essais, les rames étaient vendues à toutes les dates.
- Fiches en anglais, français, allemand et espagnol ; noms dans le jeu en six langues (treize depuis les révisions 13 et 5).
- Couvertures 1920 × 1080 prises en jeu : `sortie/mr/0.png` et `sortie/mrv/0.png`.

## Publication

Publiés par l'utilisateur le 29 décembre 2026. Textes, images et numéros mod.io en ligne sont dans [publication](../../publication/) ; le générateur les remet à chaque reconstruction.

## Jamais vu en jeu

- Les textes et les icônes dans le menu, et le groupe « Metropolis MR » de la boutique.
- Les voyageurs assis dans la MRV.
- L’intérieur depuis la salle, et les portes avec leurs signaux, dans les révisions 13 et 5.
- Les révisions 14 et 6 : MRV entière, script de couleur en continu, sons de portes en accéléré.
- Le son, les soufflets et les graphismes minimum des révisions 16 et 8.
- La caméra avant des révisions 17 et 9.
- Le milieu des portes, le seuil des soufflets et le joint du nez des révisions 18 et 10.
- La MR3V dans ces révisions : elle a les mêmes voitures que la MR6V.
- La fluidité avec plusieurs rames.

## Absent de cette première version

- Plans de ligne : les écrans sont éteints, par décision de l’utilisateur.
- Un enregistrement des MR3V et MR6V : leurs sons sont ceux de la MRV.
- Poste de secours sous le capot de la MRV.

## Reconstruire

Depuis `outils/mod` : `python reconstruire_mod.py TEMP`. Si l’aspect de la caisse change, refaire les icônes au Model Editor (`icones.py`). Les textes sont dans `textes_sortie.py`. Le résultat est dans `jeu/tf3`.
