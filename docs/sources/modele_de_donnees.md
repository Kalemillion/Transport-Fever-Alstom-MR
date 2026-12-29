# Modèle de données et règle de notation

## Fichiers

- `GPE_base_principale.sqlite` : base complète, 17 tables reliées par identifiants.
- `GPE_base_principale.xlsx` et `csv/` : mêmes tables pour tableur ou script.
- `modele_donnees.json` : géométrie seule, au format lu par les plans, Blender et la configuration du jeu.

Tout part de `outils/mod/geometrie.py` et `donnees.py`. Corriger une cote là-bas, puis relancer `tout_generer.py`, met à jour la base, les plans, la configuration et les documents.

## Statuts

| Statut | Lignes | Sens |
|---|---|---|
| CONFIRMÉE | 60 | Établie par une source probante |
| CONTRADICTOIRE | 3 | Sources incompatibles |
| ESTIMÉE | 46 | Reconstruction avec incertitude identifiable |
| HYPOTHÉTIQUE | 5 | Proposition non vérifiée |
| INCONNUE | 2 | Aucune donnée |
| MESURÉE | 48 | Mesure sur photo calibrée |
| RECOUPÉE | 18 | Plusieurs sources concordantes |

## Indice de confiance (0 à 100)

C’est un **indice de jugement**, pas une probabilité.

| Plage | Critère |
|---|---|
| 90 à 100 | Source officielle sur le matériel livré, ou observation directe sans ambiguïté |
| 75 à 89 | Source officielle antérieure à la série, ou deux méthodes concordantes |
| 60 à 74 | Une seule mesure calibrée, ou une source officielle d’étude |
| 40 à 59 | Estimation sur vue oblique, transposition d’une rame à l’autre |
| 1 à 39 | Hypothèse de travail |
| 0 | Inconnu |

## Tables principales

| Table | Lignes | Clé | Contenu |
|---|---|---|---|
| donnees | 182 | Data_ID | Toutes les données, 24 champs du § 24 |
| dimensions | 97 | Data_ID | Cotes avec bornes et méthode |
| performances | 38 | Data_ID | Vitesse, masse, effort, capacité |
| sources | 46 | Source_ID | Origines, droits, empreintes |
| photos | 43 | Photo_ID | 43 images et leur licence |
| videos | 39 | Video_ID | Vidéos et minutages |
| audio | 10 | Audio_ID | Mesures sonores |
| composants | 29 | Component_ID | Découpage du modèle |
| materiaux | 18 | Material_ID | Teintes et réglages PBR |
| animations | 7 | Animation_ID | Mouvements et événements du jeu |
| comparatif | 29 | Parametre | Écarts entre rames |
| contradictions | 16 | Contradiction_ID | Arbitrages |
| manques | 17 | Manque_ID | Lacunes |
