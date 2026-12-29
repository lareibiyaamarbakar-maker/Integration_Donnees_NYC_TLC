# Mesures de la section C

## C1. Taille sur disque (Mo)

| etoile_mo | consolidee_mo | surcout_pct |
|---|---|---|
| 2290.0 | 2433.5 | 6.3 |

## C3. Yellow brut : part des courses avec pourboire, par mode de paiement

| annee | payment_type | courses | avec_pourboire_pct |
|---|---|---|---|
| 2024 | 0 | 404666 | 14.53 |
| 2024 | 1 | 2727878 | 94.45 |
| 2024 | 2 | 502495 | 0.03 |
| 2024 | 3 | 24494 | 0.54 |
| 2024 | 4 | 64300 | 0.82 |
| 2025 | 0 | 1196176 | 6.66 |
| 2025 | 1 | 2842165 | 93.66 |
| 2025 | 2 | 418529 | 0.04 |
| 2025 | 3 | 29652 | 0.65 |
| 2025 | 4 | 105323 | 0.47 |

## C3. Yellow brut : controle du total

| annee | controle_tarif | courses | pct |
|---|---|---|---|
| 2024 | exact | 2612843 | 70.17 |
| 2024 | incoherent | 7187 | 0.19 |
| 2024 | surcharge_absente | 358185 | 9.62 |
| 2024 | surcharge_dans_extra | 745618 | 20.02 |
| 2025 | exact | 2927372 | 63.75 |
| 2025 | incoherent | 232077 | 5.05 |
| 2025 | surcharge_absente | 769786 | 16.76 |
| 2025 | surcharge_dans_extra | 662610 | 14.43 |

## C3. Yellow apres les regles : controle du total

| annee | controle_tarif | courses | pct |
|---|---|---|---|
| 2024 | exact | 2563979 | 69.77 |
| 2024 | incoherent | 6993 | 0.19 |
| 2024 | surcharge_absente | 358176 | 9.75 |
| 2024 | surcharge_dans_extra | 745618 | 20.29 |
| 2025 | exact | 2835604 | 63.31 |
| 2025 | incoherent | 229454 | 5.12 |
| 2025 | surcharge_absente | 751508 | 16.78 |
| 2025 | surcharge_dans_extra | 662610 | 14.79 |

## C4. Lignes gardees et ecartees par motif

| categorie | annee | decision | lignes | pct |
|---|---|---|---|---|
| hvfhv | 2024 | gardee | 20704437 | 100.0 |
| hvfhv | 2024 | total_negatif | 101 | 0.0 |
| hvfhv | 2025 | gardee | 21091032 | 99.999 |
| hvfhv | 2025 | total_negatif | 161 | 0.001 |
| yellow | 2024 | duree_negative | 42 | 0.001 |
| yellow | 2024 | gardee | 3674766 | 98.682 |
| yellow | 2024 | hors_periode | 33 | 0.001 |
| yellow | 2024 | total_negatif | 48992 | 1.316 |
| yellow | 2025 | duree_negative | 101 | 0.002 |
| yellow | 2025 | gardee | 4479176 | 97.546 |
| yellow | 2025 | hors_periode | 24 | 0.001 |
| yellow | 2025 | total_negatif | 112544 | 2.451 |

## C4. Lignes gardees mais signalees (les motifs se recoupent)

| categorie | annee | gardees | duree_nulle_videe | vitesse_sup_seuil | distance_nulle | distance_sup_seuil | tarif_negatif_total_positif | code_0 | paire_opposee | zones_264_265 |
|---|---|---|---|---|---|---|---|---|---|---|
| hvfhv | 2024 | 20704437 | 1 | 21 | 2510 | 71 | 165 | 0 | 0 | 873271 |
| hvfhv | 2025 | 21091032 | 5 | 7 | 2780 | 84 | 166 | 0 | 0 | 974166 |
| yellow | 2024 | 3674766 | 1104 | 1152 | 45401 | 118 | 11146 | 404618 | 42606 | 38033 |
| yellow | 2025 | 4479176 | 64167 | 1239 | 130890 | 297 | 213260 | 1161684 | 69281 | 33509 |

## C4. Controles : toutes ces valeurs doivent etre 0

| categorie | annee | totaux_negatifs | durees_negatives | hors_periode | doublons | durees_calculees_non_positives |
|---|---|---|---|---|---|---|
| hvfhv | 2024 | 0 | 0 | 0 | 0 | 0 |
| hvfhv | 2025 | 0 | 0 | 0 | 0 | 0 |
| yellow | 2024 | 0 | 0 | 0 | 0 | 0 |
| yellow | 2025 | 0 | 0 | 0 | 0 | 0 |

## C5. Variables derivees : couverture (%) et medianes

| categorie | annee | duree_pct | duree_mediane_min | vitesse_pct | vitesse_mediane_mph | vers_peage_pct |
|---|---|---|---|---|---|---|
| hvfhv | 2024 | 100.0 | 16.85 | 99.99 | 11.26 | 23.31 |
| hvfhv | 2025 | 100.0 | 16.6 | 99.99 | 11.27 | 21.56 |
| yellow | 2024 | 99.94 | 13.37 | 98.73 | 9.15 | 55.59 |
| yellow | 2025 | 98.54 | 14.08 | 95.65 | 9.38 | 54.57 |

## C5. Repartition par tranche horaire (%)

| categorie | annee | tranche_horaire | pct |
|---|---|---|---|
| hvfhv | 2024 | journee | 27.12 |
| hvfhv | 2024 | matin | 17.09 |
| hvfhv | 2024 | nuit | 12.72 |
| hvfhv | 2024 | soir | 21.77 |
| hvfhv | 2024 | soiree | 21.29 |
| hvfhv | 2025 | journee | 27.48 |
| hvfhv | 2025 | matin | 16.71 |
| hvfhv | 2025 | nuit | 12.87 |
| hvfhv | 2025 | soir | 22.11 |
| hvfhv | 2025 | soiree | 20.83 |
| yellow | 2024 | journee | 32.32 |
| yellow | 2024 | matin | 12.65 |
| yellow | 2024 | nuit | 7.28 |
| yellow | 2024 | soir | 26.43 |
| yellow | 2024 | soiree | 21.32 |
| yellow | 2025 | journee | 30.37 |
| yellow | 2025 | matin | 12.26 |
| yellow | 2025 | nuit | 9.02 |
| yellow | 2025 | soir | 26.37 |
| yellow | 2025 | soiree | 21.99 |

## C6. Confiance geographique

| categorie | annee | confiance_zone | courses | pct |
|---|---|---|---|---|
| hvfhv | 2024 | eleve | 19831166 | 95.782 |
| hvfhv | 2024 | moyen | 873271 | 4.218 |
| hvfhv | 2025 | eleve | 20116866 | 95.381 |
| hvfhv | 2025 | moyen | 974166 | 4.619 |
| yellow | 2024 | eleve | 3636733 | 98.965 |
| yellow | 2024 | faible | 22679 | 0.617 |
| yellow | 2024 | moyen | 15354 | 0.418 |
| yellow | 2025 | eleve | 4445667 | 99.252 |
| yellow | 2025 | faible | 13782 | 0.308 |
| yellow | 2025 | moyen | 19727 | 0.44 |
