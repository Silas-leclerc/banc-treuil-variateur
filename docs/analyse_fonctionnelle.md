# Analyse fonctionnelle

## Machine simulée

| Grandeur | Valeur |
|---|---|
| Charge | 1 000 kg, 1 m/s |
| Variateur | 15 kW, 29 A, réseau 400 V |
| Bus continu | 566 V à vide, 3 mF |
| Résistance de freinage | 30 ohms, active entre 660 V et 680 V |
| Frein mécanique | 200 N.m, 0,12 s de retard |
| Cycle automate | 10 ms |

## Séquence

| Étape | Rôle | Passage à la suivante |
|---|---|---|
| 0 | Arrêt | Mise sous tension et disjoncteur fermé |
| 1 | Précharge du bus | Bus au-dessus de 510 V |
| 2 | Prêt | Ordre de montée ou de descente |
| 3 | Magnétisation du moteur | 200 ms |
| 4 | Desserrage du frein | Frein vu desserré |
| 5 | Marche | Ordre relâché |
| 6 | Arrêt sur rampe | Vitesse presque nulle |
| 7 | Serrage du frein | Frein serré depuis 100 ms, retour à 2 |
| 9 | Défaut | Acquittement, retour à 0 |

Le moteur est magnétisé avant le desserrage du frein, pour pouvoir tenir la charge.

## Surveillances

| Défaut | Condition |
|---|---|
| Surtension du bus | Plus de 750 V |
| Sous-tension du bus | Moins de 400 V après la précharge |
| Disjoncteur HTA | Contact ouvert, étapes 1 à 7 |
| Température | Plus de 100 °C (alarme à 85 °C) |
| Précharge | Plus de 3 s |

En défaut, le couple est coupé, le frein serré et le contacteur ouvert. La ventilation
reste en marche. L'acquittement est refusé tant que la cause est présente, et l'opérateur
doit relâcher les boutons avant de repartir.

## Essais

| Essai | Vérification |
|---|---|
| E01 | Précharge avant pontage |
| E02 | Montée sans recul, moteur magnétisé avant le desserrage |
| E03 | Arrêt normal, frein serré |
| E04 | Descente normale, bus sous 700 V |
| E05 | Surtension du bus, coupure en 30 ms au plus |
| E06 | Disjoncteur HTA ouvert en montée |
| E07 | Disjoncteur HTA ouvert en descente |
| E08 | Perte de refroidissement, alarme puis arrêt |
| E09 | Acquittement refusé si la cause persiste |
| E10 | Pas de redémarrage intempestif |

Dans E08, le dissipateur part de 80 °C pour raccourcir l'essai.

Huit erreurs ont été introduites volontairement dans le programme pour contrôler les
essais : seuil trop haut, contact ignoré, frein desserré trop tôt, etc. Toutes sont détectées.
