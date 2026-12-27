# Météo de Lomé 2016-2025 : nettoyage et analyse exploratoire

Ce projet portant sur le nettoyage et l'analyse des données météorologiques de la ville de Lomé (Togo) s'inscrit dans le cadre d'un apprentissage des outils d'EDA et de visualisation.

Le projet s'articule principalement en 4 étapes :

1. La collecte des données
2. L'audit de la qualité des données
3. Le nettoyage et la préparation des données
4. L'analyse exploratoire

## En bref

La question posée est : comment les températures et les pluies se répartissent-elles au cours de l'année à Lomé, et quelles années se distinguent ?

- Lomé connaît deux saisons des pluies, avec des pics en juin et en octobre, séparés par un creux en août.
- Les températures ne suivent pas la pluie : le mois le plus frais (août) est aussi une saison sèche.
- L'année 2025 est la plus sèche de la série (≈ 730 mm), surtout à cause d'une grande saison des pluies très faible.

![Précipitations journalières moyennes par mois](reports/figures/pluie_moyenne_par_mois.png)

## Données

Les données sont récupérées par l'API gratuite d'Open-Meteo (archive météo) qui fournit 10 ans de données journalières (2016 à 2025) pour Lomé (latitude 6,1319 ; longitude 1,2228). Le fuseau horaire utilisé est `Africa/Abidjan`, qui correspond à l'heure de Lomé. Le script `get_data.py` télécharge les données et les enregistre dans `data/raw/`.

Les variables dans notre jeu de données sont :

- la date
- la température maximale (`temp_max`)
- la température minimale (`temp_min`)
- la température moyenne (`temp_mean`)
- la précipitation en millimètres (`precip_mm`)
- la vitesse maximale du vent en kilomètres/heure (`wind_max_kmh`)

Il est à noter que les températures sont journalières et exprimées en degrés Celsius.

## Audit qualité

La première description des données avec `.describe()` montre des températures plausibles pour Lomé. La moyenne tourne autour de 27 °C, avec un minimum de 19,2 °C et un maximum de 35,5 °C. L'écart-type est faible (environ 1,3 à 1,8), ce qui est normal sous un climat tropical côtier où les températures varient peu au cours de l'année.

La vitesse du vent est aussi plausible. La moyenne est d'environ 16,8 km/h et le maximum de 26,8 km/h.

Cependant, concernant la pluviométrie, la moyenne est de 2,87 mm mais la médiane est de 1,0 mm. La moyenne étant bien au-dessus de la médiane, la distribution est donc très asymétrique : beaucoup de jours secs ou peu pluvieux, quelques jours très pluvieux.

Le maximum de 124,1 mm en un jour est très élevé par rapport au 75e percentile (3,2 mm).

| Contrôle | Résultat |
| --- | --- |
| Valeurs manquantes | 0 |
| Doublons (lignes et dates) | 0 |
| Jours manquants dans la série | 0 |
| Incohérences physiques (Tmin > Tmoy, Tmoy > Tmax, pluie ou vent négatifs) | 0 |

Nous gardons cependant ce maximum élevé car le contexte est cohérent. Le maximum n'est pas un pic isolé mais fait partie d'un épisode pluvieux qui dure plusieurs jours donc il est peu probable que ce soit une erreur. En effet, le 11 mai 2018, les 124,1 mm sont précédés de 17,0 mm la veille et suivis de 12,2 mm puis 22,4 mm les deux jours suivants. Ce jour-là, la température maximale tombe à 27,5 °C (contre environ 30,5 °C les jours voisins) et le vent faiblit. Ce seul jour représente environ 43 % des 291 mm du mois de mai 2018.

## Nettoyage

Les données étant déjà assez propres, le nettoyage est resté léger. Nous n'avons supprimé ni corrigé aucune valeur. Les décisions prises sont les suivantes :

| Décision | Raison |
| --- | --- |
| Données brutes conservées intactes dans `data/raw/` | Pouvoir refaire tout le traitement depuis l'original |
| Renommage des variables (ex. `temperature_2m_max` devient `temp_max`) | Des noms plus courts et plus compréhensibles, avec l'unité quand il y en a une |
| Conversion de la colonne `date` en vrai format date | Elle était lue comme du texte, ce qui empêchait de regrouper par mois ou par année |
| Aucune valeur supprimée ni remplacée | Aucun manquant, aucun doublon, aucune incohérence ; le pic de 124,1 mm est conservé (voir l'audit) |
| Création de `year` et `month` | Regrouper les données par année et par mois |
| Création de `temp_range` (`temp_max` moins `temp_min`) | Mesurer l'écart entre le jour et la nuit |
| Création de `rainy_day` (précipitation d'au moins 1 mm) | Compter les jours de pluie |
| Création de `season` | Étudier les saisons (définition ci-dessous) |

Les saisons ont été définies à partir du graphique des précipitations moyennes par mois, qui montre deux pics (juin et octobre) séparés par un creux en août :

| Saison | Mois |
| --- | --- |
| Grande saison sèche | décembre à mars |
| Grande saison des pluies | avril à juillet |
| Petite saison sèche | août |
| Petite saison des pluies | septembre à novembre |

Avril (≈ 46 % de jours de pluie) est proche de mars (≈ 41 %) : c'est un mois de transition, son classement est donc un choix de seuil.

## Résultats principaux

### 1. Deux saisons des pluies

Commençons par la répartition des pluies au cours de l'année. Le graphique des précipitations moyennes par mois montre deux pics : juin (≈ 6,3 mm par jour en moyenne) et octobre (≈ 4,6 mm), séparés par un creux en août (≈ 1,8 mm). Comme la moyenne est tirée vers le haut par quelques jours extrêmes, nous avons vérifié avec la part des jours de pluie, qui donne la même forme : ≈ 76 % en juin, ≈ 37 % en août et ≈ 72 % en octobre. Nous remarquons aussi que la petite saison des pluies est plus régulière qu'intense : en septembre-octobre il pleut presque aussi souvent qu'en juin, mais moins fort.

![Part des jours de pluie par mois](reports/figures/jours_pluie_par_mois.png)

### 2. La température ne suit pas la pluie

Observons ensuite les températures moyennes journalières de chaque mois. Le mois le plus chaud est le mois de mars avec une médiane à environ 28,4 °C tandis que le mois le plus frais est le mois d'août avec une médiane à 24,8 °C. Mars et avril sont les plus chauds : mars est à la fin de la grande saison sèche et avril au début de la grande saison des pluies. Août est pourtant la petite saison sèche. Les températures ne suivent donc pas la pluie.

![Température moyenne journalière par mois](reports/figures/temp_par_mois.png)

### 3. L'écart entre le jour et la nuit (une piste)

Intéressons-nous maintenant à l'écart entre la température maximale et la température minimale d'une même journée. Il est le plus faible en juillet (≈ 4,0 °C) et reste bas en juin et en août (≈ 4,3 °C). Il est maximal en janvier (≈ 7,0 °C), le mois le plus sec. Une piste d'explication serait un ciel plus couvert en été. Un autre indice va dans le même sens : la pluie est faiblement liée à `temp_max` (corrélation ≈ -0,25) mais presque pas à `temp_min` (≈ -0,08). Cependant, nous n'avons pas de données de nébulosité pour le vérifier, et l'écart est aussi faible en juin et en juillet, donc cela n'explique pas à lui seul pourquoi août est le mois le plus frais. C'est une hypothèse, pas un résultat.

![Écart moyen jour/nuit par mois](reports/figures/ecart_jour_nuit.png)

### 4. Les pluviométries annuelles et le déficit de 2025

Intéressons-nous enfin aux pluviométries annuelles. L'année la plus pluvieuse est 2017 (≈ 1 300 mm) tandis que la plus sèche est 2025 (≈ 730 mm). On remarque aussi une chute consécutive après 2023 et une variabilité interannuelle marquée, entre ≈ 730 mm et ≈ 1 300 mm.

![Précipitations totales par année](reports/figures/pluie_annuelle.png)

Le déficit pluvial de 2025 est principalement dû à la grande saison des pluies qui n'a pas été au rendez-vous par rapport aux années précédentes. De mai à juillet 2025, il est tombé environ 250 mm contre environ 470 mm en moyenne sur 2016-2024. Cet écart d'environ 215 mm représente environ 60 % du déficit annuel (≈ 730 mm contre ≈ 1 080 mm en moyenne). Mai, juin et juillet 2025 sont chacun les plus faibles de la série pour leur mois (juin de très peu).

![Précipitations mensuelles totales](reports/figures/pluie_annee_mois.png)

## Limites

- Les données utilisées sont des données de réanalyse sur grille et non celles d'un pluviomètre. Elles sont donc plus lisses que des mesures de station, ce qui explique l'absence de valeurs manquantes relevée dans l'audit. Les valeurs extrêmes (comme les 124,1 mm) peuvent différer de celles d'un pluviomètre.
- Le seuil qui définit un jour pluvieux a été fixé à 1 mm et les saisons sont définies sur la base des moyennes mensuelles sur les 10 ans de données.
- Dix ans de données ne suffisent pas pour parler de tendance climatique.
- L'hypothèse du ciel couvert n'est pas prouvée, faute de données de nébulosité.

## Reproduire le projet

Les commandes ci-dessous sont pour Windows (PowerShell).

```
git clone <https://github.com/david-s-23/projet-meteo.git>
cd projet-meteo
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python get_data.py
```

Il faut ensuite exécuter les notebooks dans l'ordre : `01_audit.ipynb`, `02_cleaning.ipynb` puis `03_eda.ipynb`. Le notebook 02 produit les données nettoyées et le notebook 03 enregistre les graphiques dans `reports/figures/`.


## Structure du dépôt

```
projet-meteo/
├── data/
│   ├── raw/          (données brutes d'Open-Meteo)
│   └── clean/        (données nettoyées)
├── notebooks/
│   ├── 01_audit.ipynb
│   ├── 02_cleaning.ipynb
│   └── 03_eda.ipynb
├── reports/
│   └── figures/      (graphiques utilisés dans ce README)
├── get_data.py
├── requirements.txt
├── .gitignore
└── README.md
```