# Tableau comparatif MR3V, MR6V, MRV

> Statuts et confiance : voir [la règle de notation](../sources/modele_de_donnees.md). La confiance est un indice de jugement, pas une probabilité.

| Caractéristique | MR3V | MR6V | MRV | Sources | Conf. | Différence | Conséquence pour le modèle | Mutualisation | Variante propre |
|---|---|---|---|---|---|---|---|---|---|
| Lignes | 16 et 17 | 15 | 18 | S001;S008 | 97 |  | Afficheurs, marquages |  | oui |
| Voitures | 3 | 6 | 3 | S001;S008 | 99 |  | Compositions .mu.lua | MR3V et MR6V : mêmes modèles | oui |
| Longueur | ≈ 54 m | ≈ 108 m | ≈ 47 m | S001;S008 | 90 | MRV plus courte de 7 m que MR3V | extent des .mdl |  | oui |
| Largeur (m) | 2,8 | 2,8 | 2,5 | S001 / S008 | 88 | -0,3 m | Maillage distinct | MR3V = MR6V | oui |
| Pas de voiture (m) | 18,0 | 18,0 | 14,98 | S001 / M03+S006 | 82 | -3,02 m | Maillage distinct | MR3V = MR6V | oui |
| Caisse intermédiaire (m) | 17,09 | 17,09 | 13,96 | M01 / M03+S007 | 80 | -3,13 m | Maillage distinct | MR3V = MR6V | oui |
| Intercirculation (m) | 0,91 | 0,91 | 0,89 | M01 / M03+S007 | 80 | -0,02 m | Écart sous l’incertitude : gabarit commun possible | MR3V = MR6V | non |
| Entraxe des portes (m) | 6,0 | 6,0 | 4,6 | S001 / M03 | 76 | -1,4 m | Maillage distinct | MR3V = MR6V | oui |
| Vantaux visibles (m) | 1,875 | 1,875 | 1,85 | M01 / M03 | 75 | -0,025 m | Écart sous l’incertitude : gabarit commun possible | MR3V = MR6V | non |
| Seuil / rail (m) | 1,1 | 1,1 | 1,1 | S001 / S011+M03 | 82 | 0,0 m | Écart sous l’incertitude : gabarit commun possible | MR3V = MR6V | non |
| Hauteur max. (m) | 4,0 | 4,0 | 3,95 | S001 / M03 | 55 | -0,05 m | Maillage distinct | MR3V = MR6V | oui |
| Limite blanc / bleu (m) | 1,928 | 1,928 | 1,92 | M01 / M03 | 72 | -0,008 m | Écart sous l’incertitude : gabarit commun possible | MR3V = MR6V | non |
| Bas des baies (m) | 2,041 | 2,041 | 2,04 | M01 / M03 | 72 | -0,001 m | Écart sous l’incertitude : gabarit commun possible | MR3V = MR6V | non |
| Haut des baies (m) | 3,059 | 3,059 | 3,03 | M01 / M03 | 72 | -0,029 m | Écart sous l’incertitude : gabarit commun possible | MR3V = MR6V | non |
| Empattement (m) | 2,39 | 2,39 | 2,28 | M02 / M03+M08 | 68 | -0,11 m | Maillage distinct | MR3V = MR6V | oui |
| Diamètre de roue (m) | 0,86 | 0,86 | 0,84 | M02 / M03 | 52 | -0,02 m | Écart sous l’incertitude : gabarit commun possible | MR3V = MR6V | non |
| Bogies | Châssis extérieur | Châssis extérieur | Flexx Eco, châssis intérieur | V005;S010 | 80 | Architecture opposée | Deux familles de bogies | MR3V = MR6V | oui |
| Captage | Pantographe 1 500 V | Pantographe 1 500 V | Troisième rail 1 500 V | S001;S009 | 95 |  | Pas de pantographe sur MRV | MR3V = MR6V | oui |
| Baies par face et voiture intermédiaire | 4 larges + 2 petites | 4 larges + 2 petites | 2 larges + 2 petites | M01;M03 | 85 |  | Découpe du flanc | MR3V = MR6V | oui |
| Baie latérale de cabine | non | non | oui | P008;I-01 | 92 |  | Voiture d’extrémité MRV |  | oui |
| Signature lumineuse | Anneau épais segmenté | Anneau épais segmenté | Filet fin + barre basse | I-07;I-02 | 88 |  | Maillages émissifs distincts | MR3V = MR6V | oui |
| Capacité | ≈ 500 | ≈ 1 000 | 350 | S001;S008 | 88 |  | seatProvider, compartments |  | oui |
| Vitesse max. | 110 km/h | 110 km/h | 100 (110 technique) | S001;S008;S015 | 93 |  | topSpeed |  | oui |
| Masse à vide | ≈ 100 t | ≈ 200 t | INCONNUE (≈ 78 t supposés) | S005 | 50 |  | weightEmpty |  | oui |
| Intérieur | Bleu et rouge, sol clair | Bleu et rouge, sol clair | Bleu, vert et rouge, sol foncé | P002;P013;V005 | 88 |  | Coques et textures distinctes | MR3V = MR6V | oui |
| Livrée | Bleu clair, blanc, bas gris | Bleu clair, blanc, bas gris | Bleu plus soutenu, blanc, bas gris | M05 | 55 | Teintes prélevées ; charte IDFM générale : RAL 50555, 9003 et 9006 | Deux jeux de textures | MR3V = MR6V | oui |
| Son de traction | INCONNU | INCONNU | ≈ 860 Hz fixe, puis raie montante ≈ 100 Hz/s | M04 | 50 | Aucun son MR exploitable | Mods : sons de la MRV prêtés aux MR, par décision de l’utilisateur | Aucune à ce jour | oui |
| Animation des portes | 2 vantaux louvoyants, 0,83 m | 2 vantaux louvoyants, 0,83 m | 2 vantaux, 0,83 m, type à confirmer | S001;M01;M03 | 60 | Durées non mesurées | Mêmes courbes, gabarits voisins | MR3V = MR6V | non |
| Animation du captage | Pantographe | Pantographe | Aucune | S001;S009 | 90 |  | Pas de nœud pantographe sur MRV | MR3V = MR6V | oui |

**À retenir.** MR3V et MR6V utilisent les mêmes voitures : seule la composition change. La MRV est un autre train, plus court, plus étroit, à bogies différents et sans pantographe.
