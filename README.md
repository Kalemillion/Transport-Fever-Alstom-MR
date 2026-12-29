# Alstom Metropolis MR3V, MR6V et MRV — mod Transport Fever

*Français · [English](README.en.md)*

Coulisses du mod des métros du Grand Paris Express, pour Transport Fever 3 et Transport Fever 2 : recherches, cotes, plans, maquettes Blender, scripts qui construisent le mod, contrôles et modèle 3D. Le mod lui-même se trouve sur mod.io : **6635409** (TF3) et **6635373** (TF2).

![MR6V](modele_3d/apercu_MR6V.webp)

| Rame | Lignes | Voitures | Dossier |
|---|---|---|---|
| MR3V | 16 et 17 | 3 | [monographie](docs/rames/monographie_MR3V.md) |
| MR6V | 15 | 6 | [monographie](docs/rames/monographie_MR6V.md) |
| MRV | 18 | 3 | [monographie](docs/rames/monographie_MRV.md) |

## Organisation

| Dossier | Contenu |
|---|---|
| `modele_3d/` | Les trois rames et leurs voitures en glTF 2.0, avec un fichier Blender : [notice](modele_3d/LISEZMOI.md) |
| `docs/` | `suivi/` (rapport, index, journal), `sources/`, `rames/`, `modele/`, `mod/`, `qualite/` |
| `donnees/` | Cotes, sources, composants et incertitudes, en SQLite, Excel, CSV et JSON |
| `plans/` | Plans cotés, en SVG et PNG |
| `maquettes/` | Fichiers Blender, FBX, textures, rendus et éclairage |
| `references/` | Photos libres utilisées pour mesurer |
| `controle/` | Superpositions sur photo et rapports de contrôle |
| `sons/` | Sons du mod, prises d’origine, écoutes et simulateur (`simulator/index.html`) |
| `icones/` | Icônes prises au Model Editor |
| `publication/` | Textes et images des versions en ligne, `tf3/` et `tf2/` |
| `outils/mod/` | Tous les scripts |
| `archives/` | Premier essai du mod, encore lu par l’audit |
| `jeu/` | Le mod construit. Absent du dépôt : il se reconstruit |

## Par où commencer

| Pour… | Ouvrir |
|---|---|
| Comprendre l’ensemble | [Rapport général](docs/suivi/rapport_general.md) |
| Trouver un livrable | [Index](docs/suivi/index_livrables.md) |
| Suivre les versions du mod | [Fiche de sortie](docs/mod/fiche_sortie.md) |
| Modéliser | [Guide Blender](docs/modele/guide_blender.md) |
| Lire une cote | [Plans](plans/svg) ou [base de données](docs/sources/modele_de_donnees.md) |
| Savoir ce qui manque | [Informations manquantes](docs/qualite/informations_manquantes.md) |

## Reconstruire

Il faut Windows, Transport Fever 3, Blender 5.3, et Python avec `numpy`, `scipy`, `pillow`, `lupa`, `openpyxl`, `resvg_py` et `zstandard`. Depuis `outils/mod` :

| Commande | Effet |
|---|---|
| `python reconstruire_mod.py TEMP` | Mod TF3 complet dans `jeu/tf3`, contrôles compris |
| `python exporte_tf2.py` | Mod TF2 dans `jeu/tf2`, à partir du précédent |
| `python export_3d.py` | `modele_3d/`, à partir du mod TF3 |
| `python tout_generer.py` | Données, plans et documents |
| `python audit.py` | Contrôle du dossier : [résultat](docs/qualite/audit.md) |

L’allègement des mailles (`alleger_rames.py`) et quelques contrôles appellent des outils communs aux autres trains de l’auteur, rangés hors de ce dépôt (`~/Code/Transport_Fever/Trains`), avec Node.js et meshoptimizer. Sans eux, le mod ne se reconstruit pas en entier. Les chemins de Blender et du jeu sont en tête des scripts.

## Noms des fichiers

Minuscules sans accent ni espace. Exceptions : les noms des rames (`MR3V`, `MR6V`, `MRV`), les codes des sources et des photos, et les noms imposés par le jeu.

Les images en ligne sont des copies WebP (avec perte, qualité 80), faites par `outils/mod/copie_git.py`. Les données et les scripts citent les originaux, en PNG ou JPG, qui n’y sont pas : les photos se retrouvent par les [attributions](docs/sources/attributions_photos.md), les plans et les rendus se refont. Aucune vidéo.

## Droits

- **Mod** : intégralement généré par Claude Opus 5.6, pour toutes les étapes de sa conception. Toute modification est autorisée, sans demander l’accord de personne.
- **Photos** : CC0, sauf P015 (CC BY-SA 4.0), converties en WebP ; voir les [attributions](docs/sources/attributions_photos.md). Les images officielles sont citées par lien, pas copiées.
- **Sons** : tirés d’une vidéo de GPEx-Explorer sur la ligne 18.
- **Logos, marques et motif du tissu** : ils appartiennent à leurs titulaires et sont employés sans leur autorisation. L’autorisation ci-dessus ne les couvre pas, ni les photos, ni les sons.

Reconstruction indépendante, sans lien avec Alstom, la Société des grands projets ou Île-de-France Mobilités.
