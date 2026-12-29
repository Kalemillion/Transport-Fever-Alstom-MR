# Guide sonore

**Les deux mods ont leurs sons depuis les révisions 11 (MR) et 3 (MRV).** Ils viennent tous de la MRV : aucun enregistrement des MR3V et MR6V n’est exploitable. Rien n’a encore été entendu en jeu.

## Maquette de la MRV (28 décembre 2026)

Ouvrir `sons_mrv/simulator/index.html`. Sons tirés de V011 (« Cabride de la ligne 18 », GPEx-Explorer, tous droits réservés), fournie par l’utilisateur. Script : `sons_mrv.py`.

| Vitesse | Traction et freinage |
|---|---|
| 0 à 27 km/h | Ton fixe ≈ 860 Hz |
| 27 à 42 km/h | Ton fixe ≈ 1 190 Hz |
| Plus de 42 km/h | Tons proportionnels à la vitesse, raie principale ≈ 33 Hz par km/h |

Limites : prise faite à bord, donc plus sourde qu’un son extérieur ; bruit de roulement mêlé aux sons de moteur ; niveaux peut-être modifiés par le réglage automatique de l’appareil. La mise en boucle n’a été contrôlée que par la mesure.

## Ce que l’on sait

| Phase | MRV | MR3V et MR6V |
|---|---|---|
| Démarrage | Raie fixe ≈ 860 Hz et harmoniques | Inconnu |
| Montée en vitesse | Raie montante ≈ 100 Hz par seconde, mesurée sur deux vidéos | Inconnu |
| Freinage | Deux raies descendantes, l’une au double de l’autre | Inconnu |
| Portes | Ouverture : signal alterné ≈ 1 715 et 2 200 Hz. Fermeture : ton ≈ 1 915 Hz pendant 6 à 7 s | Inconnu |
| Arrêt | Raies ≈ 100, 200, 500 et 660 Hz, station comprise | Inconnu |

Détail et références : [catalogue audio](../sources/catalogue_audio.md). Le son réel des MR reste inconnu. L’utilisateur a décidé le 28 décembre 2026 de leur donner les pistes de la MRV ; c’est un emprunt, pas une reproduction.

## Dans les mods

`sons_mod.py`, appelé par `construire_mod.py`, écrit le dossier `sound` de chaque mod : `gpe_motrice.snd.lua`, `gpe_remorque.snd.lua` (sans traction ni freinage électrique), `gpe.script.lua` et les WAV mono 16 bits 48 kHz.

| Sons | Pilotage |
|---|---|
| Traction, 5 plages | Volume selon la puissance, hauteur selon la vitesse à partir de 42 km/h |
| Freinage électrique, 4 plages | Volume selon le freinage, hauteur selon la vitesse à partir de 42 km/h |
| Fin de freinage | Fonction du jeu, juste avant l’arrêt |
| Roulement, 3 plages | Vitesse |
| Ventilation | Toujours, plus audible à l’arrêt |
| Portes, joints | Événements du jeu |
| Crissement (retiré) | Accélération latérale (v²/R) ou courbe serrée ; épisodes, 7 tronçons de 40 m sur 10, propres à chaque voiture |
| Avertisseur | Aucun, à la demande de l’utilisateur |

**Réglages choisis par le calcul, à corriger à l’oreille**, en tête de `sons_mod.py` : le jeu démarre et freine plus fort que le vrai train, donc les sons suivent une vitesse ralentie (`VITESSE`, `FREIN`) ; le volume général est `GAIN`, `GAIN_EV` pour portes et joints, la distance d’écoute `PORTEE`. L’utilisateur ayant jugé le volume « largement trop faible » (29 décembre 2026), les révisions 14 et 6 montent de 8 dB, avec un limiteur, et doublent les portées. Au début d’un freinage rapide, le ton part donc plus bas que dans la réalité. Depuis les révisions 13 et 5, le signal d’ouverture dure exactement l’ouverture (2,8 s) ; celui de fermeture part 1 s avant le mouvement et se tait quand les portes sont closes (4,05 s). Les boucles employées sont les prises d’origine, pas les versions reconstruites.

**Portes et vitesse de simulation** (demande de l’utilisateur, 29 décembre 2026) : `addEventParam01` lit `gameSpeedUp`, la vitesse de lecture suit `PORTES_LECTURE` et le volume `PORTES_VOLUME`. Le ton monte donc en accéléré. Pour le garder, il faudrait des enregistrements étirés, déclenchés par le script : aucun son du jeu n’emploie ce moyen, non essayé.

**Haute vitesse** (demande de l’utilisateur, 29 décembre 2026) : la traction doit dominer l’ambiance. Au-dessus de 58 km/h, `raies` isole dans les prises de moteur les raies à 8,25, 16,5 et 33 Hz par km/h (la dernière très basse : dominante, elle donnait un bruit suraigu) ; `ROULE` baisse le roulement avec la vitesse ; `PUISSANCE` soutient la traction à vitesse stable. `python sons_bilan.py DOSSIER_SOUND mr|mrv` donne l’équilibre et fabrique une écoute.

## Crissement en courbe (non utilisé depuis le 29 décembre 2026)

L’utilisateur a retiré ce son des mods installés. Pour le remettre : `CRISSE` dans `sons_mod.py`.

`crissement.py` le fabrique depuis V011. La ligne a des courbes de 250 à 450 m de rayon (OpenStreetMap). Dans ces courbes, et pas dans les lignes droites comparées, on relève trois paires de raies fixes :

| Paire, à 63 km/h | Écart |
|---|---|
| 4 691 et 4 774 Hz | 83 Hz |
| 5 770 et 5 878 Hz | 108 Hz, 78 Hz à 52 km/h |
| 6 799 et 6 912 Hz | 113 Hz |

L’écart de la deuxième paire se resserre quand la vitesse baisse : c’est le comportement attendu d’une roue qui sonne en tournant.

- **Vient de l’enregistrement** : les six raies, leurs proportions et leurs battements, pris dans une seule courbe de 583,3 à 590,3 s.
- **Choisi** : le volume (à bord, le vrai est environ 33 dB sous le roulement, presque inaudible), un léger souffle de frottement, les creux adoucis, les épisodes.
- **Seuils** : net à 0,96 et 1,2 m/s² d’accélération latérale, faible à 0,5, absent dans deux courbes prises plus lentement (0,57 et 0,80). Sous 200 m de rayon, le réglage est une extrapolation.
- **MR3V et MR6V** : même son. Leurs roues peuvent sonner autrement.

À écouter dans `sons_mrv/crissement` : `ecoute_1` le vrai passage, `ecoute_2` le même avec les aigus seuls et remontés, `ecoute_3` une simulation dans le mod.

## Mesures à refaire en priorité

Son de traction des MR, portes isolées, passage à vitesse stabilisée, ambiance intérieure.
