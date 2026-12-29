# Guide d’intégration dans Transport Fever 3

Vérifié sur la documentation (T001, T002) et sur les fichiers du jeu installé (T003). Les règles de Transport Fever 2 ne s’appliquent pas.

## État de `mod_preliminaire`

| Élément | État |
|---|---|
| `mod.json`, `_metadata/modinfo.json`, `strings.json` | Écrits, syntaxe vérifiée |
| 5 `.mdl`, 3 `.mu.lua`, 16 `.ani` | Écrits, lus par un interpréteur Lua, nœuds et animations recoupés |
| 84 maillages `.msh` | **À produire** : liste dans [controle_config_tf3.json](../../controle/controle_config_tf3.json) |
| Matériaux `.mtl`, textures, icônes | **À produire** |
| Essai dans le jeu | **Non fait** |

Le mod ne peut donc pas encore être chargé. Ne pas le copier tel quel dans le jeu.

## Mod d’essai

`archives/versions/kalemillion_gpe_essai_*.zip` est complet : maillages, matériaux, textures unies et icônes. Il est écrit directement par `construire_mod.py`, sans passer par le Model Editor. Voir la [fiche d’essai](fiche_essai.md). Le tableau ci-dessus décrit `mod_preliminaire`, qui reste le gabarit du modèle final.

## Arborescence

```
grand_paris_express_1/
├── mod.json                 identifiant, révision, sévérités
├── strings.json             textes fr et en
├── _metadata/modinfo.json   nom, résumé, auteur, étiquettes
└── content/vehicle/train/
    ├── gpe_mr/              mr_extremite, mr_motrice, mr_remorque, mr3v.mu, mr6v.mu
    │   ├── ani/  mat/tex/  msh/  icons/
    └── gpe_mrv/             mrv_extremite, mrv_remorque, mrv.mu
```

Noms en minuscules, sans espace. Fichiers texte en UTF-8 sans BOM. Un chemin commençant par `::/` désigne le jeu de base ; un chemin relatif désigne le dossier du fichier.

## Conventions

- Unité : le mètre. X vers l’avant, Y vers la gauche, Z vers le haut, origine au niveau du rail.
- Les matrices `transf` sont écrites par lignes ; la translation occupe la dernière.
- `extent` fixe l’espacement des voitures. Il s’arrête au milieu de l’intercirculation : 9,00 m du centre pour les MR, 7,49 m pour la MRV. Les attelages restent en dehors.

## Étapes

1. Modéliser depuis les maquettes, exporter un FBX par niveau (`_lod0`, `_lod1`, `_lod2`).
2. Ouvrir le Model Editor. Activer l’option de coordonnées Blender dans l’onglet d’import.
3. Importer le dossier `vehicle-train+gpe_mr/`, puis `vehicle-train+gpe_mrv/`.
4. Reprendre dans chaque `.mdl` les blocs `metadata`, `animations` et `lods` de la version préliminaire. L’import peut réinitialiser certaines valeurs : comparer après chaque passage.
5. Fabriquer les icônes dans l’éditeur.
6. Lancer la validation, puis le [plan d’essais](../qualite/plan_validation_jeu.md).

## Points délicats

| Sujet | Règle |
|---|---|
| Voitures non vendues seules | `multipleUnitOnly = true` **et** `filterTags = { }` |
| Voiture de queue | Même `.mdl` avec `forward = false` |
| Bogies | Les essieux sont enfants du bogie et figurent dans `railVehicle.config.axles` ; le transformateur par défaut les oriente |
| LOD sans essieux | Deux `fakeBogies` par caisse |
| Pantographe | Le transformateur des trains du jeu n’anime pas de pantographe. Position fixe d’abord, à la hauteur du fil du jeu ; les réglages `pantographMin` et `pantographMax` n’existent que pour les trams |
| Vitrages | `sorted = true`, sinon l’ordre d’affichage est faux |
| Lumière intérieure | Masque 32 à l’intérieur, 2 à l’extérieur |
| Pièces en miroir | Matériau `two_sided` avec `flipNormal = false` |
| Portes | Quatre animations partagées par famille, relatives à la position fermée |

## Exemples du jeu les plus proches

| Besoin | Modèle | Ce qu’il apporte |
|---|---|---|
| Automotrice électrique multiple | `es1_lastochka` | Trois types de voiture, composition retournée, feux |
| Intercirculation souple | `fs_etr_450` | Soufflet à os et appuis chez la voiture voisine |
| Rame réversible simple | `metroliner` | Deux voitures identiques tête-bêche |
| Métro ancien | `m_300` | Circulation sur voie non électrifiée |
| Pantographe piloté | `changchun3000` (tram) | Réglages de hauteur |

Ils servent de modèles de structure. Aucun de leurs fichiers n’est copié, aucune de leurs valeurs n’est attribuée aux rames réelles.

## Distribution

Le téléversement vérifie le mod et limite sa taille (500 Mo). Pas de script `.py`, de `.blend` ni de `.fbx` dans l’envoi. N’envoyer que du contenu dont les droits sont acquis : les photos CC0 et CC BY-SA de ce dossier restent des références de travail.
