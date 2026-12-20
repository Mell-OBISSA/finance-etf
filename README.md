# Investir en ETF sur le long terme : la force des versements réguliers

Projet personnel qui met des chiffres sur ma façon d'épargner : un ETF actions large, des versements réguliers chaque mois, et le temps long. Analyse en Python à partir de l'histoire de l'indice S&P 500.

## Pourquoi ce projet

J'investis une partie de mon épargne en ETF, avec une règle simple : verser un montant fixe chaque mois, sans essayer de deviner le bon moment. Avec ce projet, je vérifie sur des données réelles si cette méthode marche vraiment sur le long terme, et à quelles conditions.

## Les données

Série historique du S&P 500 (indice actions américain, proxy d'un ETF large), établie par Robert Shiller et mise à disposition au format CSV par datahub.io :

- cours mensuel du S&P 500 depuis 1871 ;
- dividendes (réinvestis dans l'analyse) ;
- indice des prix à la consommation, pour raisonner aussi en euros constants.

Les données ne sont pas stockées dans le dépôt : elles sont chargées depuis leur URL publique au lancement du script.

## Ce que montre l'analyse

Chiffres obtenus en décembre 2026, avec des données qui vont jusqu'à fin 2026.

- **Versements réguliers** : un plan de 100 euros par mois sur les 25 dernières années (301 versements, soit 30 100 euros) atteint environ 170 000 euros (dividendes réinvestis, montants nominaux), soit près de six fois la mise.
- **Robustesse selon l'année de départ** : sur toutes les fenêtres de 20 ans depuis 1950, le plan finit toujours au-dessus du total versé, avec un multiple compris entre 1,5 et 8 (médiane autour de 3). Le résultat dépend de la période, mais il reste positif.
- **Il faut tenir** : depuis 1960, l'indice a connu des reculs allant jusqu'à près de 50 % depuis un sommet. La stratégie ne fonctionne que si l'on continue à verser pendant ces baisses, au lieu de vendre.

J'en retiens que les versements réguliers lissent le prix d'achat (on achète plus de parts quand les prix sont bas), et que le temps passé investi compte davantage que le moment où l'on commence.

### Figures

| | |
|---|---|
| ![Croissance long terme](figures/01_croissance_long_terme.png) | ![Simulation versements](figures/02_simulation_versements.png) |
| ![Robustesse selon le départ](figures/03_robustesse_depart.png) | ![Pires reculs](figures/04_pires_reculs.png) |

## Reproduire l'analyse

```bash
pip install -r requirements.txt
python src/analyse.py
```

## Stack technique

Python, pandas, NumPy, matplotlib, seaborn.

## Avertissement

Ce projet est une analyse personnelle à but pédagogique, pas un conseil en investissement. Les performances passées ne préjugent pas des performances futures.

## Pistes d'amélioration

- Comparer plusieurs allocations (actions seules, mélange actions et obligations).
- Ajouter les frais (frais de courtage, frais de l'ETF) et la fiscalité.
- Raisonner en euros constants pour toute l'analyse, et pas seulement sur le graphique de long terme.
