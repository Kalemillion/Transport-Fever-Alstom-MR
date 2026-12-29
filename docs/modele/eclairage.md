# Éclairage des salles, en lux

Scènes Blender des trois rames, relues depuis les mods de `jeu/tf3` (MR révision 9, MRV révision 1), le 28 décembre 2026. Calculé et vu dans Blender, **rien vu en jeu**. Aucun mod modifié.

Consigne : 150 lux à 80 cm du sol, 4 500 K, seuils des portes 75 lux au sol (S034, p. 32 à 38).

| Lux, moyenne : scène / lampes du jeu | MR3V et MR6V | MRV |
|---|---|---|
| Salle, à 80 cm | 148 / 149 | 147 / 150 |
| Seuils des portes, au sol | 96 / 89 | 104 / 96 |
| Couloir, au sol | 119 / 114 | 112 / 114 |
| Intercirculations, à 80 cm | 97 / 119 | 83 / 119 |
| Parois | 86 / 94 | 91 / 96 |
| Plafond | 43 / 25 | 28 / 14 |

- **Scène** : toutes les lampes à la même luminance (578 cd/m²), réglée pour 150 lux de moyenne en salle. Luminance unique : hypothèse.
- **Lampes du jeu** : formule de `light_util.fs`, inclinaison de la surface comprise ; 150 lux = 1,139, équivalence relevée sur le MI20. Lumière ambiante du jeu et reflets non comptés. Sans l'inclinaison (échelle 1,5 de `config_tf3.py`), la salle donne 147 à 149 lux : même conclusion.
- **Plafond** : les 100 lux environ d'`INTERIEURS_MR.md` ne comptent pas l'inclinaison ; avec elle, 25.
- **Couleur** : [1, 0,93, 0,82] vaut 5 800 K ou 5 100 K, selon que le jeu lit la couleur en linéaire ou en sRVB (inconnu). 4 500 K serait [1, 0,73, 0,50] ou [1, 0,87, 0,74].

Dans chaque dossier : `vues.jpg`, `carte_lux.png`, `<rame>_lumiere.blend` (ouvrir, pavé numérique 0, affichage « Rendu »), `bilan.json`. Le détail des lampes du jeu est dans `lampes_jeu.json`.

Refaire : `bash outils/mod/lumiere/lumiere.sh [lux] [kelvins] [sans]`.
