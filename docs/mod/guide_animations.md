# Guide des animations

| Fiche | Éléments | Mouvement | Course | Durée | Statut | Déclenchement |
|---|---|---|---|---|---|---|
| Portes | 2 vantaux par baie | Déport vers l’extérieur puis glissement le long de X | 0,07 m puis 0,83 m | 2,8 s | **Hypothèse** pour la durée et le déport ; course déduite des vantaux mesurés | `open_doors_left`, `open_doors_right`, `open_all_doors` et leurs fermetures |
| Roues | Essieux | Rotation autour de Y | un tour pour 2,70 m (MR), 2,64 m (MRV) | selon la vitesse | Établi | `railVehicle.config.axles` |
| Bogies | Nœud parent des essieux | Rotation autour de Z | selon la courbe | continu | Établi | Transformateur par défaut |
| Pantographe, MR seulement | Bras inférieur, bras supérieur, archet | Rotation autour de Y | de replié à 6,16 m en atelier | inconnue | Position mesurée, course hypothétique | Fixe dans la première version |
| Soufflets | Peau extérieure et intérieure | Déformation entre deux voitures | selon la courbe | continu | Principe établi | Maillage à deux os |
| Feux | Anneau ou filet, barre | Allumé ou éteint | | instantané | Établi | Cabine tournée vers l’avant de la voiture : blanc `front_forward_parts_on/off`, rouge `back_backward_parts_on/off` |
| Voyants de porte | Témoins orange intérieurs | Allumé ou clignotant | | inconnue | Présence vue sur P002 | Mêmes événements que les portes |
| Éclairage intérieur | Deux lignes continues | Allumé ou éteint | | | Établi | Lumière liée au nœud d’aménagement |
| Écrans | Bandeau au-dessus des portes | Éteints | | | Décision de l’utilisateur du 29 décembre 2026 | Aucune |

## Portes : séquence de référence

| Temps | État |
|---|---|
| 0 à 0,4 s | Le vantail sort de 7 cm |
| 0,4 à 2,8 s | Il glisse de 0,83 m, avec départ et arrivée progressifs |
| Fermeture | Signal pendant 1 s, puis mêmes clés à l’envers ; portes closes à 4,05 s |

La séquence existe dans les maquettes Blender (images 1 à 62 à 24 images par seconde) et dans les fichiers `.ani`. Le son et l’image partent ensemble dans le jeu : si un vrai enregistrement de porte est obtenu un jour, refaire les clés d’après lui.

Le type louvoyant est établi pour les MR. Pour la MRV, il est déduit du seuil saillant visible sur P017.

## Pantographe des MR

Cotes prises sur P008 : pied à X = -6,45 m, articulation à -7,85 m et 5,04 m du rail, archet à -5,55 m et 6,16 m. L’articulation pointe vers l’intercirculation. L’archet réel devra être ramené à la hauteur du fil du jeu.

## Changement de sens

Au terminus, les feux s’inversent. Chaque extrémité porte donc deux jeux de lampes au même endroit : un blanc et un rouge. Le jeu en montre un seul. Contrôler l’absence de superposition au premier départ.
