# Spécifications des niveaux de détail

| Niveau | Distance | Triangles par voiture | Contenu |
|---|---|---|---|
| LOD0 | 0 à 100 m | 25 000 à 40 000 | Tout : intérieur, portes et essieux animés |
| LOD1 | 100 à 400 m | 6 000 à 9 000 | Caisse et nez simplifiés, sièges en blocs, portes dans la caisse, roues à 12 côtés |
| LOD2 | 400 à 1 600 m | 300 à 800 | Silhouette, bandes de couleur, vitrage opaque |
| LOD intermédiaire, facultatif | 200 à 400 m | 1 500 à 2 500 | Seulement si le saut entre LOD1 et LOD2 se voit |

Plafond : 50 000 triangles par voiture au LOD0. Une MR6V proche représente alors 150 000 à 240 000 triangles.

## Pourquoi ces budgets

- Six voitures de MR6V, 24 essieux et 72 vantaux : la répétition pèse plus que le détail d’une pièce.
- Le jeu utilise le même maillage pour toutes les occurrences : réutiliser roue, essieu, vantail et siège.
- Les métros circulent souvent en nombre et en tunnel : le LOD1 compte autant que le LOD0.
- Les vitrages transparents coûtent cher : les rendre opaques à partir du LOD1.

## À préserver à toute distance

Silhouette du nez, limites bleu et blanc, rythme des portes et des baies, soufflets noirs, anneau ou filet lumineux.

## Matériaux et textures

- Quatre à cinq matériaux par famille : extérieur, intérieur, vitrage, soufflet, feux du jeu.
- Une texture extérieure 4096, une intérieure 4096, partagées par toutes les voitures d’une famille.

## État des maquettes

Les maquettes ont trois niveaux, de l’ordre de 13 500 triangles pour une extrémité MR au LOD0, 330 au LOD1 et 66 au LOD2. Les chiffres exacts figurent dans le [protocole de contrôle](../qualite/protocole_et_controles.md). Leur LOD1 est plus simple que la cible.

Les budgets sont des **cibles de travail** tirées des recommandations du jeu et des modèles livrés. Aucun essai de performance n’a été fait.

## Mods publiables

Depuis les révisions 13 et 5, les deux mods ont quatre niveaux (0–40, 40–120, 120–400, 400–1 600 m) ; plafonds de près fixés par l’utilisateur, 200 000 triangles par rame et 300 000 pour la MR6V : chiffres dans la [fiche de sortie](../mod/fiche_sortie.md).
