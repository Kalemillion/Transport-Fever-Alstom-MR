# Mesure du nez MR sur cinq photos

Scripts qui ont produit `../entrees/nez_MR.json` et `../entrees/cameras_MR.json`. Python avec `numpy`, `scipy`, `Pillow`, lancé **depuis ce dossier**.

Copier d’abord dans `ph/` les photos P005, P006, P008, P009 et P010, sous les noms `P005.jpg`, etc. Elles ne sont pas dupliquées ici.

| Ordre | Script | Rôle |
|---|---|---|
| 1 | `traces.py` | Pixels relevés à la main sur les photos. Copie de référence : `../entrees/traces_MR.json` |
| 2 | `ba.py` | Position des cinq appareils photo, calés ensemble. Écrit `cams.json` |
| 3 | `courbes.py` | Contours en volume : anneau, pare-brise, joint. Écrit `courbes.json` |
| 4 | `surf.py` | Surface de la face avant. Écrit `face.json` |
| 5 | `prep.py` | Rassemble tout. **Remplace** `../entrees/nez_MR.json` |
| | `mes.py`, `mes2.py`, `mes3.py`, `duom.py` | Mesures ponctuelles : attelage, carénages, bogie, dessous |
| | `voitures_intermediaires.py` | Mesures des voitures 2 à 6 et du raccord ; `V()` corrige la dérive de P005 par le pas de 18 m |
| | `accord_voiture2.py` | Écart entre photo et rendu sur la voiture 2, distorsion de l’objectif déduite. Attend les rendus P005 et P008 en 4 000 px dans `m4/` |
| | `comp.py`, `duo.py` | Photo, rendu et superposition côte à côte |

## MRV

`mrv/` contient les scripts de `../entrees/nez_MRV.json`, `cameras_MRV.json` et `traces_MRV.json`, sur P015, P016 et P018. Même ordre : `traces.py`, `ba_mrv.py` (écrit `cams.json`), `surf_mrv.py` (écrit `face.json`), `prep_mrv.py`. `ortho.py`, `bog.py`, `ech.py` et `der*.py` sont des mesures ponctuelles. `ortho.py` demande l’image I-01, à récupérer à sa source sous `ph/I-01.jpg` : elle n’est pas libre et n’est pas copiée ici.

## Avertissement

La chaîne a tourné dans un dossier de travail ; seuls les chemins ont changé dans cette copie, qui n’a pas été relancée.
