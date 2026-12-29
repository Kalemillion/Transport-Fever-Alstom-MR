# Guide des matériaux et des textures

## Textures attendues

| Suffixe | Contenu | Format |
|---|---|---|
| `_alb` ou `_albo` | Couleur, avec opacité pour le verre | DDS BC7 |
| `_nrm` | Relief | DDS BC5 |
| `_mga` | Métal, brillance, occlusion | DDS BC7 |
| `_cdr` | Zone recolorable, saleté, rouille | DDS BC7 |

Taille maximale 4096 × 4096. Densité visée : 128 à 170 px par mètre à l’extérieur. Un flanc MR de 17,09 m occupe alors 2 200 à 2 900 px. Le canal « gloss » du jeu est l’inverse de la rugosité.

## Matériaux du jeu

| Usage | Type | Réglage |
|---|---|---|
| Extérieur | `PHYSICAL_NRML_MAP_CBLEND_DIRT` | `lightMask` 2 |
| Intérieur | même type | `lightMask` 32 |
| Vitrages | `PHYS_TRANSPARENT_NRML_MAP_CBLEND_DIRT` | `sorted = true` |
| Soufflet déformé | `SKINNING_PHYS_NRML_MAP` | deux peaux |
| Feux | matériaux émissifs du jeu | aucun fichier à créer |

## Valeurs de départ

La liste chiffrée est dans [LIVREES.md](../rames/livrees.md) et dans la table `materiaux`. Points à retenir :

- laques bleue et blanche brillantes, rugosité 0,25 à 0,30 ;
- bas gris satiné, 0,40 ; toiture mate, 0,55 ;
- masque noir très lisse, 0,08 ;
- soufflet noir mat, 0,85 ; tissus, 0,90 ;
- bande de roulement en acier poli, seule surface franchement métallique.

**Ces réglages sont des estimations visuelles.** Les couleurs viennent de photos dont l’éclairage n’est pas connu. Deux corrections ont été appliquées : neutralisation du blanc et mise à niveau de la clarté. Pour le bleu, le blanc et le gris, partir de la charte IDFM de 2025 : RAL 50555, RAL 9003 et RAL 9006 pailleté.

## Vieillissement

Rames neuves : saleté légère en bas de caisse et sur les bogies, aucune rouille sur la caisse. Le jeu ajoute l’usure avec l’âge.

## Interdits

- Coller une photo de référence dans une texture distribuée.
- Reprendre un logo sans autorisation.
- Reprendre les marquages « en essais ».
- Copier une texture du jeu : y faire référence par son chemin `::/`.

## Découpe conseillée des textures

1. Flanc droit et flanc gauche séparés, à cause des textes.
2. Face avant à part, à densité plus forte.
3. Toiture et sous-caisse en densité réduite.
4. Bogie commun à toute la famille.
