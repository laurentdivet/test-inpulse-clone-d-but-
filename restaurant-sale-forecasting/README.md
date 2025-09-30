# Art à l’Ère du Machine Learning  
## Analyse Prédictive pour les Restaurants

---

## 📑 Table des Matières
- [Contexte du Projet](#contexte-du-projet)
- [Sources de Données](#sources-de-données)
- [Guide du Dépôt](#guide-du-dépôt-notebooks-de-recherche--scripts)
- [Contexte du Restaurant](#contexte-du-restaurant)
- [Distribution des Ventes par Jour](#distribution-des-ventes-par-jour)
- [Régression Linéaire de Base](#régression-linéaire-de-base)
- [Corrélation](#corrélation)
- [Valeurs Aberrantes](#valeurs-aberrantes)
- [Feature Engineering](#feature-engineering)
- [Processus de Modélisation](#processus-de-modélisation)
- [Évaluation du Modèle](#évaluation-du-modèle)
- [Prédictions](#prédictions)
- [⚙️ Installation (Utilisation du Pipeline)](#️-installation-utilisation-du-pipeline)
- [🚀 Exécution du Pipeline](#-exécution-du-pipeline)
- [📊 Résultats Générés](#-résultats-générés)
- [🛠 Dépendances](#-dépendances)
- [✨ Roadmap](#-roadmap)

---

## Contexte du Projet

L’industrie de la restauration fonctionne avec des marges très faibles, généralement autour de 5% du chiffre d’affaires.  
Pour chaque 1€ de ventes :  
- 0,30–0,35€ vont aux matières premières,  
- 0,30–0,35€ à la main-d’œuvre,  
- et il ne reste que 0,30–0,40€ pour les frais fixes (loyer, assurances, énergie, marketing, etc.).  

Un outil fiable de prévision des ventes permet :  
* **Optimisation du personnel** | Ajuster les effectifs selon l’affluence prévue.  
* **Réduction du gaspillage alimentaire** | Anticiper les volumes de préparation quotidienne.  
* **Gestion de stock allégée** | Éviter l’immobilisation de trésorerie et la péremption.  
* **Marketing ciblé** | Concentrer les efforts sur les périodes creuses.  

Ce projet pilote s’appuie sur des données réelles d’un restaurant deux étoiles à Brooklyn (NY) pour construire un outil complet de prévision des ventes basé sur le machine learning.  

---

## Sources de Données

* **Données de ventes** | Issues du POS du restaurant (détails des tickets, agrégées en totaux par service dîner).  
* **Réservations & Couverts** | Issues de la plateforme Resy (vérité terrain pour les couverts).  
* **Météo** | Via l’API DarkSky (19h30 chaque jour), coordonnées obtenues via l’API Yelp.  

---

## Guide du Dépôt (notebooks de recherche & scripts)

* [Modèle Final](https://github.com/maks-p/restaurant_sales_forecasting/blob/master/final_model.ipynb)  
* [Notebook d’EDA](https://github.com/maks-p/restaurant_sales_forecasting/blob/master/final_eda.ipynb)  
* [Mise en place AWS RDS](https://github.com/maks-p/restaurant_sales_forecasting/blob/master/load_aws_rds.ipynb)  
* [API Yelp](https://github.com/maks-p/restaurant_sales_forecasting/blob/master/restaurant_info.py)  
* [API DarkSky](https://github.com/maks-p/restaurant_sales_forecasting/blob/master/weather.py)  

**Scripts de production (pipeline actuel) :**
- `insert_fake_sales.py` → génère des ventes factices (tests)  
- `sync_sales.py` → synchronisation des ventes POS / TastyIgniter / OSPOS  
- `prepare_dataset.py` → préparation des datasets détaillés et agrégés  
- `train_model.py` → entraînement du modèle + sauvegarde des features  
- `predict_sales.py` → prévisions 7/15/30 jours + graphiques + dashboard interactif  
- `run_pipeline.py` → pipeline complet end-to-end  

---

## Contexte du Restaurant

Restaurant deux étoiles situé à Brooklyn (NY).  
CA intérieur : **5,14 M$** en 2018 (64 360 couverts).  
CA extérieur (terrasse) : **0,73 M$** en 2018.  

📊 Le restaurant est régulier toute l’année, avec pics le week-end et légère saisonnalité.  

![heatmap](https://user-images.githubusercontent.com/42282874/63281562-f7297a00-c27a-11e9-930f-656c418bc3f7.png)

---

## Distribution des Ventes par Jour

![sales_distribution](https://user-images.githubusercontent.com/42282874/63530975-8a5dec00-c4d5-11e9-8a66-351039c9df75.png)

Week-ends plus volatils → écart-type plus élevé.  

---

## Régression Linéaire de Base
RMSE = 1303.80
MAE = 991.15

yaml
Copier le code

---

## Corrélation

Corrélation modeste mais présente entre température et ventes intérieures.  

![sales_temp_corr](https://user-images.githubusercontent.com/42282874/63530976-8af68280-c4d5-11e9-9888-2bdbddc0c45f.png)

---

## Valeurs Aberrantes

- Définies comme > 3σ.  
- Imputées par la médiane du jour concerné.  
- 12 jours corrigés (1,3%).  

---

## Feature Engineering

- **Clusters mensuels** (K-Means)  
- **Tendance de ventes** (MA7 / MA28)  
- **Température en classes** (KBinsDiscretizer)  
- **Précipitations durant le service**  
- **Autres variables météo** (humidité, probabilité pluie)  
- **Calendrier** (jours fériés, ponts du dimanche)  

---

## Processus de Modélisation

### Régression Linéaire + Lasso
RMSE = 1194.88
MAE = 901.92

shell
Copier le code

### XGBoost (GridSearchCV)
RMSE = 1140.57
MAE = 863.03

yaml
Copier le code

---

## Évaluation du Modèle

MAE par jour de semaine :

| Jour | MAE  |
|------|------|
| Lundi | 740 |
| Mardi | 882 |
| Mercredi | 868 |
| Jeudi | 660 |
| Vendredi | 986 |
| Samedi | 1002 |
| Dimanche | 901 |

MAE global : **863 (5,7%)**  

---

## Prédictions

Prévisions semaine suivante :  

| Date       | Ventes Prévues |
|------------|----------------|
| 2019-07-01 | 13 052 |
| 2019-07-02 | 12 649 |
| 2019-07-03 | 13 205 |
| 2019-07-04 | 13 234 |
| 2019-07-05 | 14 759 |
| 2019-07-06 | 15 657 |
| 2019-07-07 | 13 957 |

---

## ⚙️ Installation (Utilisation du Pipeline)

### Linux / macOS
```bash
chmod +x env_setup/setup_env.sh
./env_setup/setup_env.sh
source venv/bin/activate
Windows
powershell
Copier le code
env_setup\setup_env.bat
venv\Scripts\activate
🚀 Exécution du Pipeline
bash
Copier le code
python run_pipeline.py
Étapes exécutées :

🔄 Synchronisation des ventes

🧹 Préparation du dataset

🤖 Entraînement du modèle

📊 Génération des prévisions (CSV + PNG + Dashboard HTML)

📊 Résultats Générés
data/dataset_sales.csv (détail)

data/dataset_sales_global.csv (agrégé)

Prévisions : predictions_7d.csv, predictions_15d.csv, predictions_30d.csv

Graphiques PNG (plots/)

Dashboard interactif : dashboard_forecasts.html

🛠 Dépendances
Développement : env_setup/requirements.txt (versions stables récentes)

Production : env_setup/requirements_freeze.txt (versions figées)

Mise à jour après ajout d’un package :

bash
Copier le code
pip install <package>
pip freeze > env_setup/requirements_freeze.txt
✨ Roadmap
 Intégrer la météo dans le pipeline de prod

 Ajouter prévisions hebdo/mensuelles

 Générer automatiquement un rapport PDF des prévisions
