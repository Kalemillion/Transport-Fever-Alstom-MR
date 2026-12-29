# Cahier des charges du mod

## Objet

Trois rames indivisibles pour Transport Fever 3 : MR3V, MR6V et MRV. Un seul mod, `grand_paris_express`, sans dépendance.

## Contenu attendu

| Rame | Voitures à modéliser | Composition | Longueur |
|---|---|---|---|
| MR3V | motrice d’extrémité, remorque | extrémité, remorque, extrémité retournée | 54 m |
| MR6V | les deux précédentes et la motrice intermédiaire | E, R, M, M, R, E | 108 m |
| MRV | motrice d’extrémité, remorque | extrémité, remorque, extrémité retournée | 47 m |

Soit **cinq modèles de voiture** pour trois rames.

## Exigences

| N° | Exigence | Critère de réception |
|---|---|---|
| E1 | Cotes principales conformes à la base | Écart de 5 cm au plus par voiture |
| E2 | Face avant fidèle | Superposition avec P010 (MR) et P018 (MRV), 3 cm sur le contour |
| E3 | MRV sans pantographe | Aucun nœud ni maillage de ce nom |
| E4 | Portes fonctionnelles des deux côtés | Ouverture côté quai seulement, sans traverser la caisse |
| E5 | Feux blancs devant, rouges derrière, inversés au changement de sens | Essai en terminus |
| E6 | Rame indivisible | Voitures absentes du dépôt, rame seule proposée |
| E7 | Capacités 500, 1 000 et 350 dans les fichiers | Le dépôt affiche le quart : environ 125, 250 et 87 |
| E8 | Intérieur visible et éclairé | Vue depuis la caméra embarquée |
| E9 | Trois niveaux de détail au moins | Voir [spécifications LOD](../modele/specifications_lod.md) |
| E10 | Aucun contenu tiers sans droit | Aucune photo dans les textures, aucun son de vidéo, logos neutres ou autorisés |
| E11 | Textes en français et en anglais | Aucune clé brute affichée |
| E12 | Aucune erreur au chargement | Journal du jeu et outil de validation propres |

## Hors périmètre

Voie à troisième rail, façades de quai, stations, annonces vocales, conduite automatique propre au GoA4, variantes d’essai.

## Décisions déjà prises

- Capacités réelles dans les fichiers. Le jeu en affiche le quart, comme pour tous ses trains.
- Livrée de série, sans les marquages « en essais ».
- Les trois rames exigent une voie électrifiée, MRV comprise (option B des [fiches](fiches_reel_et_jeu.md)).
- Aucun conducteur visible.

## Décisions qui attendent

- Logos : demander une autorisation à Île-de-France Mobilités, ou dessiner des marques neutres.
- Nom de l’auteur dans `modinfo.json`, laissé à compléter.
- Masse de la MRV et puissance des MR, si une source apparaît.
