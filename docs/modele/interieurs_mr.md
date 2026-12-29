# Intérieurs des MR3V et MR6V

![Poste de tête, capot du pupitre, about et vue longitudinale, rendus dans Blender](../../maquettes/rendus/MR_interieur.webp)

**État au 27 décembre 2026.** Les trois voitures MR ont un intérieur détaillé, dans les mêmes fichiers Blender que leurs extérieurs. Il est exporté dans la [mod d’essai](../mod/fiche_essai.md) : révision 5 vue en jeu à l’arrêt ; révision 6 (éclairage, tissu) vue en jeu le 28 décembre avec des voyageurs, bonne sauf le capot, trop blanc de nuit ; corrigé depuis la révision 7, pas encore vu en jeu.

![Photos à gauche, modèle à droite, mêmes points de vue](../../controle/comparaison_MR_interieur.webp)

*Photos P002, P003 et P004, licence CC0. Le modèle n’a ni reflets de vitre, ni écrans allumés.*

## Fichiers

| Fichier | Rôle |
|---|---|
| `scripts/amenagement_mr.py` | Places assises et voyageurs debout. Sert au modèle, aux plans et au mod |
| `scripts/modele_mr_interieur.py` | Construit les objets `int_coque`, `int_details`, `int_sieges`, `int_barres`, `int_lumieres`, `int_pupitre` |
| `scripts/entrees/cameras_MR_interieur.json` | Caméras calées sur P002, P003 et P004 |
| `scripts/rendu_mr_interieur.py` | Rendus de contrôle ; `envers` peint en rouge les faces vues par l’arrière |

## Places assises

| Voiture | Places | Statut | Base |
|---|---|---|---|
| Motrice d’extrémité | 29 | Mesuré sur la partie visible, complété | P002, P003 |
| Remorque | 30 | Disposition lue, cotes reprises de l’extrémité | P004, V005 |
| Motrice intermédiaire | 30 | **Hypothétique** : copie de la remorque | Aucune photo |

Soit 88 places par MR3V et 178 par MR6V, environ 18 % des 500 et 1 000 voyageurs. S001 annonce environ 20 %. Les deux banquettes basses de tête ne sont pas comptées.

## Ce qui est mesuré et ce qui ne l’est pas

| Partie | Statut | Base |
|---|---|---|
| Plafond, lignes LED, bandeau noir, corniche | Mesuré, à quelques centimètres | P002, P003, P004 |
| Barres, barre centrale en Y, couronnes ovales | Mesuré | P002, P003 |
| Sièges bleus doubles, sièges rouges, panneau d’appui | Mesuré | P002, P003, P004 |
| Sol moucheté, zones foncées, seuils jaunes | Selon la charte, à la demande de l’utilisateur ; les photos montrent des carrés au pas de 0,107 m | S035 |
| Tissu des sièges : dessin, mouchetures, teintes | Dessin repris du MI20 et de la charte, lignes réglées sur les photos. Coupe de chaque siège **au hasard** | P002 à P004, S036 |
| Piliers, poignées de porte, poignée d’urgence, soubassement | Mesuré | P002, P003 |
| Témoins orange des portes | Position mesurée ; toujours éteints | P002 |
| Capot fermé du pupitre | Existence établie, forme **estimée** : aucune photo du capot fermé | S001 p. 11 ; charnières et équerres vues sur P001 |
| Pupitre et commandes, sous le capot | **Estimé** : photo sans caméra calée | P001 |
| Banquettes basses de tête, entourage du pare-brise | **Estimé** | V005 |
| About et passage d’intercirculation | **Estimé** | P002, de loin |
| Places pour fauteuil roulant | Absentes : emplacement inconnu | S001 |

Un siège bleu proche de la caméra de P003 s’écarte d’environ 25 cm des deux autres photos. P002 et P004 s’accordent : ce sont elles qui sont suivies.

## Pupitre : fermé en service

Les MR roulent sans conducteur. Le pupitre ne sert qu’à la conduite manuelle, au dépôt ou en secours, et reste masqué en service (S001, p. 11). P001 le montre capot ouvert, dans un atelier. Le modèle a donc le capot fermé.

Le pupitre de P001 existe quand même dessous, pour les caméras curieuses qui traversent le capot. La pièce `int_pupitre` échappe exprès au retrait des faces cachées et à l’ombrage, et n’est dessinée qu’à moins de 25 m.

![Sous le capot, relu depuis les fichiers du mod](../../controle/essai_MR_sous_capot.webp)

## Éclairage

La charte définit six éclairages pour le métro (S034, p. 32 à 38). Les photos disent lesquels existent sur le train.

| Éclairage | Règle | Sur les photos | Dans le modèle |
|---|---|---|---|
| Principal | 150 lux à 80 cm du sol, homogène, 4 500 K | Deux lignes continues (P002, P003) | 149 lux en moyenne, 4 500 K |
| Indirect | Suffisant pour éclairer le pavillon | Plafond clair, couronnes ovales, spots | Plafond éclairé : 25 lux calculés avec l’inclinaison de la surface, sans la lumière ambiante du jeu ([étude en lux](eclairage.md)) |
| Sous les sièges | 15 lux au sol | Halos au sol (P002, P004), lampes non visibles | Sol éclairé, lampes non modélisées |
| Intercirculation | 150 lux, objectif | Aucun ruban identifiable | 147 lux calculés, aucun ruban inventé |
| Signalétique des portes | Ruban d’au moins 400 mm, couleur variable | Ruban orange allumé (P002) | Orange fixe, 440 mm ; couleurs en service inconnues |
| Seuil de porte | 75 lux au sol | Lampe ronde au pied d’un montant (P002) | 89 lux en moyenne ; une lampe par montant, en face aussi par **hypothèse** |

Le jeu n’a pas d’unité en lux. L’échelle retenue est celle du MI20. Depuis la révision 10, la teinte des lampes est celle de la charte, 4 500 K, écrite [1 ; 0,97 ; 0,93] depuis la révision 13 ; les lux n’ont pas changé.

### Même aspect jour et nuit

Demande de l’utilisateur du 28 décembre 2026. Le jeu double l’exposition la nuit. Le shader « neige » installé sur cette machine réduit en plus les lampes de véhicules à 60 % le jour. Le mod compense avec deux jeux qui se relaient, de 6 h à 20 h puis de 20 h à 6 h :

- **salle** : toujours son aspect de nuit. Les lampes sont 2,58 fois plus fortes le jour, un compromis entre 2 (jeu d’origine) et 3,33 (jeu avec ce shader) ; l’écart visible reste d’environ 12 % dans les deux cas ;
- **anneau de face, blanc ou rouge** : toujours son aspect de jour, donc deux fois moins fort la nuit ;
- **phares** : ils éclairent la voie devant le train, avec les réglages des trains du jeu (force 3, portée 25 m) ; à l’arrière, deux lampes rouges de 5 m.

Depuis les révisions 13 et 5, lampes et bandeaux ont la même teinte, [1 ; 0,97 ; 0,93] : avec [1 ; 0,727 ; 0,502], l’utilisateur a vu la salle jaune en jeu.

Le jeu ajoute le reflet des lampes à la couleur, quelle que soit la brillance. Une surface claire et penchée vers la salle, comme le bord du capot, sort donc vite blanche : agir sur la lumière ou sur la teinte, pas sur la rugosité.

## Sol

Depuis la révision 10, le sol suit le cahier design sol d’IDFM (S035, octobre 2023) :

- deux revêtements mouchetés, clair (NCS S 5502-B) et foncé (NCS S 8502-B), aux teintes déjà retenues pour le MP14 ; motif redessiné, grains de 2 à 6 mm d’après P011, P013 et P014 ;
- clair dans les passages et les plateformes, foncé sous les sièges et à la place fauteuil, coins libres arrondis à 70 mm ;
- symbole fauteuil de 209 × 250 mm, à 300 mm de l’appui rouge, dos vers l’appui ;
- seuils des portes jaunes, rainures conservées.

**Écart avec le vrai train** : les rames photographiées (P002 à P004) ont un sol clair à petits carrés, sans zone foncée ni seuil jaune. L’utilisateur a demandé la conformité aux prescriptions. La place fauteuil est supposée devant le panneau d’appui rouge.

Code : `sol_idfm.py` (zones, symbole) et `tissu_idfm.py` (motif, au bas de la planche du tissu).

## Charte d’Île-de-France Mobilités

Les cahiers S034, S035 et S036 donnent la règle générale. Ils sont une référence de travail : aucune image, aucun fichier n’en est repris.

| Sujet | Charte | Rames photographiées | Retenu |
|---|---|---|---|
| Tissus | Bleu moyen majoritaire, rouge aux places prioritaires | Conforme | Comme la charte |
| Lignes du tissu | Verticale foncée, horizontales plus claires | Verticale, vague, trait fin et hachures bleu marine ; seule la ligne pleine est claire et passe devant | Comme les photos |
| Rouge 13 | Cramoisi | Cramoisi, plus clair | Teinte de la charte, clarté des photos |
| Barres | Blanches, inox en bas des barres de passage | Blanches, pied en inox | Selon les photos |
| Sol | Deux gris mouchetés, zones foncées, seuils jaunes | Grille de carrés, sans zone foncée ni seuil jaune | Comme la charte, demande de l’utilisateur (CX16) |
| Éclairage sous les sièges | Demandé | Non visible | Non modélisé |

Le motif du tissu est protégé (« Tous droits réservés Île-de-France Mobilités »). Il est maintenant reproduit en entier dans une texture redessinée (`tissu_idfm.py`), sans image reprise de la charte ni des photos. Il est employé sans autorisation, par décision de l’auteur du 28 décembre 2026 : voir le [journal](../suivi/journal_et_reprise.md).

## Tissu

Même tissu que le MI20 : la charte est commune. Repris de son script `siege.py` : dessin de la p. 33, échelle (2,28 mm par unité), fond bleu, mouchetures en rangées, coussins coupés au hasard (p. 63), encodage des textures.

Trois écarts, mesurés sur les photos des MR :

- **Rouge :** le MI20 est passé à un rouge orangé (188, 38, 28) d’après ses propres photos. Celles des MR montrent un cramoisi (206, 36, 60), comme la charte. Fond retenu : (192, 28, 52).
- **Lignes :** marine sauf la ligne pleine, bleu clair, qui coupe la verticale.
- **Mouchetures :** 37 % de la surface, mesurés sur P002.

Le bleu tombe juste : (26, 125, 177) en moyenne sur la planche, (31, 127, 186) sur P002. De loin, le jeu affiche cette teinte moyenne, sans le dessin.

## Volontairement absent

- Plans de ligne : écrans présents mais éteints, par décision de l’utilisateur.
- Prises USB. Logos et pictogrammes sont posés dans le mod depuis la révision 13 (`marques.py`).

## Reconstruire

L’intérieur est refait avec chaque voiture : `modele_mr_extremite.py`, puis `modele_mr_intermediaire.py -- remorque|motrice|raccord`.
