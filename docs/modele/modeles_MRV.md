# Rame MRV, extérieur détaillé

![MRV](../../maquettes/rendus/MRV_exterieur_trois_quarts.webp)

**État au 27 décembre 2026.** L’extérieur est complet dans Blender et exporté dans la [révision 4 du mod d’essai](../mod/fiche_essai.md). Cette révision a été validée en jeu le même jour, sauf les voyageurs. L’intérieur détaillé est décrit dans [INTERIEURS_MRV.md](interieurs_MRV.md).

| Fichier | Contenu |
|---|---|
| `MRV_motrice_extremite.blend` | Voitures 1 et 3 |
| `MRV_remorque.blend` | Voiture 2 |
| `MRV_raccord.blend` | Soufflet, cadre médian, câbles de toiture |
| `MRV_exterieur.blend` | Rame assemblée |

## Cotes corrigées

Trois photos libres de la même tête (P015, P016, P018) ont été calées ensemble. Elles corrigent des valeurs tirées jusque-là d’une seule vue de profil (contradiction CX15).

| Cote | Avant | Maintenant |
|---|---|---|
| Pointe du nez, depuis la porte centrale | 8,52 m | 8,08 m |
| Bout d’attelage | 8,92 m | 8,66 m |
| Empattement de bogie | 2,41 m | 2,28 m |
| Longueur de nez à nez | 47,0 m | 46,12 m |
| Longueur sur attelages | non établie | 47,3 m |

Les 47 m d’Alstom comptent donc très probablement les attelages. Alstom ne l’a pas confirmé.

## Ce qui est mesuré et ce qui ne l’est pas

| Partie | Statut | Base |
|---|---|---|
| Face avant : masque, filet lumineux, pare-brise | Mesuré | P015, P016, P018 |
| Limites des couleurs sur le nez | Mesuré | P016, P018 |
| Caisse, portes, baies | Mesuré | I-01, recoupé sur P016 et P020 |
| Carénage, absorbeurs, attelage | Mesuré, détails estimés | P015, P016, P018 |
| Position des bogies | Mesuré | I-01, P016 |
| Bogies, frotteurs | Formes relevées, profondeur estimée | P016, P017, I-01 |
| Moteurs et réducteurs | **Estimé** | Cachés sur toutes les photos |
| Dessous de la motrice | Relevé, profondeur estimée | I-01 d’un côté, P016 de l’autre |
| Dessous de la remorque, côté gauche | **Estimé** : symétrie supposée | Aucune photo |
| Toiture | Profil relevé, dessus **estimé** | I-01 |
| Soufflet et câbles de toiture | Aspect relevé, plis estimés | I-01, P016 |
| Intérieur | Voir [INTERIEURS_MRV.md](interieurs_MRV.md) | P011 à P014 |

I-01 sert de référence de mesure seulement : l’image n’est ni copiée ni redistribuée. Logos, numéros et mentions « Train d’essai » sont absents.

## Contrôles

**Accord avec les photos.** 631 points relevés sur les contours de la tête et sur le flanc :

- 602 points à moins de 25 mm du modèle, 1,8 mm d’écart moyen ;
- 29 points au-delà, jusqu’à 1,08 m. Le suivi automatique s’y est accroché au logo, à l’attelage ou au décor du hall ; c’est visible sur les photos. Avec eux, la moyenne monte à 18,8 mm et le contrôle automatique signale six séries.

Avant l’ajustement, 97 autres points aberrants avaient été retirés par un tri automatique. Ces photos ont servi à mesurer le nez : ce contrôle prouve que le maillage suit les relevés, pas que les relevés sont justes.

| Rame | Valeur |
|---|---|
| Longueur de nez à nez, sur absorbeurs, sur attelages | 46,12 m, 46,58 m, 47,30 m |
| Largeur hors tout, seuils compris | 2,58 m |
| Hauteur | 3,96 m |
| Vide entre voitures | 0,89 m |
| Triangles affichés, extérieur seul | 135 342 |
| Faces dégénérées, échelles négatives | 0 et 0 |
| Faces à l’envers visibles autour des voitures 2 et 3 | 2,7 pour mille des rayons, surtout dans le raccord |

Superpositions : [P015](../../controle/superposition_MRV_extremite_P015.webp), [P016](../../controle/superposition_MRV_extremite_P016.webp), [P018](../../controle/superposition_MRV_extremite_P018.webp). Détail : `controle/controle_MRV_extremite.json` et `controle_MRV_exterieur.json`.

## Refaire les modèles

Depuis `outils/mod`, avec Blender 5.3 :

1. `blender --background --factory-startup --python modele_mrv.py -- motrice`, puis `remorque`, puis `raccord`
2. `blender --background --factory-startup --python assemble_mr.py -- MRV`
3. `blender --background ../../maquettes/MRV_motrice_extremite.blend --python verif_mrv.py`
4. `blender --background ../../maquettes/MRV_exterieur.blend --python verif_mr_rames.py`

Corriger les scripts, jamais les `.blend`.
