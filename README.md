# HealthStream-Adaptive

**Traitement de signaux physiologiques à grande échelle et étude des alarmes d’arythmie en soins intensifs**

Projet de master en Data Science et IA, réalisé en binôme. Notre question de recherche est la suivante. Combien de flux physiologiques un système peut-il traiter simultanément tout en respectant des contraintes de latence et de détection des véritables alarmes ?

La première version couvre le traitement par lots. Elle décode **750 enregistrements**, contrôle la qualité des signaux et compare les comptages obtenus avec Pandas, Hadoop MapReduce et Spark SQL. Les trois moteurs retrouvent les **10 mêmes effectifs** par catégorie et par annotation.

[Guide de prise en main pour le binôme](docs/team_responsibilities.md) · [État d’avancement](docs/etat_avancement.md) · [Notebook exécuté](notebooks/01_healthstream_dataset_exploration.ipynb) · [Rapport de validation](results/summary.json) · [Revue bibliographique](docs/literature_review.md)

## Résultats sur les données publiques

Nous utilisons le jeu d’entraînement du [PhysioNet Challenge 2015](https://physionet.org/content/challenge-2015/1.0.0/). Les annotations fournies avec les données indiquent si chaque alarme est vraie ou fausse. Les effectifs ci-dessous décrivent cet échantillon.

| Indicateur | Résultat |
|---|---:|
| Enregistrements décodés | 750 sur 750 |
| Alarmes vraies | 294 (39,2 %) |
| Fausses alarmes | 456 (60,8 %) |
| Fréquence d’échantillonnage | 250 Hz |
| Valeurs analysées avant l’alarme | 206 100 000 |
| Enregistrements avec au moins une valeur non finie | 108 |
| Enregistrements avec au moins un canal constant pendant les 10 dernières secondes | 59 |

![Distribution des alarmes par catégorie et par annotation](results/alarm_types.png)

Les annotations proviennent des fichiers d’origine. Aucun classifieur n’a encore été entraîné. Pour examiner les signaux, comparer [l’alarme vraie a142s](results/a142s_pre_alarm.png) et [la fausse alarme a123l](results/a123l_pre_alarm.png). Les deux exemples concernent l’asystolie.

## Architecture de la version actuelle

```mermaid
flowchart TD
    A["PhysioNet · training.zip"] --> B["Python et WFDB · décodage local"]
    B --> C["Inventaire CSV · 750 lignes"]
    B --> D["Notebook · graphiques et qualité"]
    A --> E["HDFS · 4 enregistrements complets"]
    C --> F["Pandas · référence locale"]
    C --> G["HDFS · inventaire complet"]
    G --> H["MapReduce sur YARN"]
    G --> I["Spark SQL en mode local à 2 threads"]
    I --> J["Parquet sur HDFS puis relecture"]
    F --> K["Comparaison des 10 groupes"]
    H --> K
    J --> K
```

Le cluster comprend un maître et deux nœuds de travail Docker sur le même ordinateur. HDFS conserve deux copies de chaque bloc. Les traitements de comptage lisent les métadonnées. La capacité de traitement de flux simultanés reste à mesurer.

## Reproduire l’analyse sous Windows

### 1. Installer les dépendances Python

Utiliser Python 3.13 et PowerShell depuis la racine du dépôt. Si le projet est déjà ouvert dans VS Code, passer directement à la création de l’environnement.

```powershell
git clone --branch feature/data-exploration https://github.com/oussama-jarroud/healthstream-adaptive.git
Set-Location healthstream-adaptive
```

```powershell
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pip check
```

Le fichier [requirements.txt](requirements.txt) regroupe les bibliothèques de lecture et d’analyse, les outils du notebook et les outils de test. Pour lire le notebook dans VS Code, installer les extensions Python et Jupyter, puis sélectionner le noyau de `.venv`.

### 2. Construire l’inventaire

```powershell
.venv\Scripts\python -m src.ingestion.inventory
Get-Content results/summary.json
Import-Csv data/processed/recording_inventory.csv | Select-Object -First 3
```

Le premier lancement récupère l’archive officielle puis contrôle les fichiers et les annotations. Les exécutions suivantes réutilisent l’archive locale. Prévoir environ 1,2 Go pour les fragments de téléchargement, l’archive et les données extraites, en plus de Python et Docker. Les données brutes et le CSV détaillé restent hors de Git.

Le [notebook](notebooks/01_healthstream_dataset_exploration.ipynb) permet aussi de reconstruire l’inventaire et de régénérer les graphiques avec **Exécuter tout**.

### 3. Vérifier les résultats enregistrés

Après la création de l’inventaire, cette commande compare les trois CSV publiés à un nouveau calcul local. Elle fonctionne sans Docker.

```powershell
.venv\Scripts\python -m src.processing.batch
```

### 4. Relancer les traitements Hadoop et Spark

Cette étape suppose un cluster Docker **déjà configuré**. Le dépôt fournit les scripts de traitement. La création du cluster reste externe. L’environnement utilisé comprend PowerShell 7, Docker Desktop, Hadoop 3.3.6, Spark 3.5.1 avec PySpark sur le maître et Python 3.10 sur les travailleurs.

```powershell
docker ps --filter name=hadoop
docker exec hadoop-master hdfs dfsadmin -report
docker exec hadoop-master yarn node -list
pwsh -NoProfile -File infrastructure/hadoop/run.ps1
```

Le script vérifie les fichiers transférés, lance MapReduce puis Spark et compare les sorties. Consulter le [guide de démarrage et de dépannage](docs/run_instructions.md) si les services sont arrêtés. Les exécutions créent des répertoires HDFS distincts et actualisent les résultats locaux.

### 5. Tester le code

```powershell
.venv\Scripts\python -m pytest -q
.venv\Scripts\ruff check src tests notebooks
.venv\Scripts\ruff format --check src tests notebooks
```

## Repères dans le dépôt

| Répertoire | Contenu |
|---|---|
| [src/ingestion](src/ingestion) | Téléchargement, lecture WFDB et validation |
| [src/processing](src/processing) | Comptages Pandas, MapReduce et Spark SQL |
| [infrastructure/hadoop](infrastructure/hadoop) | Transfert vers HDFS et lancement des traitements |
| [tests](tests) | Tests reproductibles sur des données de contrôle |
| [results](results) | Graphiques, synthèse JSON, tableaux et journaux d’exécution |
| [docs](docs) | [Bilan en français](docs/etat_avancement.md), [architecture](docs/architecture.md), [guide du code](docs/code_walkthrough.md) et [dictionnaire des données](docs/data_dictionary.md) |

## Suite du projet

Le binôme étudiera la comparaison de modèles, la simulation de flux avec Kafka et Spark Structured Streaming et le routage des prédictions selon la qualité du signal, la confiance et la charge. Une surcharge ne devra jamais suffire à supprimer une alarme. Les [critères expérimentaux](docs/experimental_protocol.md) et la [répartition du travail](docs/team_responsibilities.md) décrivent cette phase future.

Prototype universitaire sans validation clinique. Le code est publié sous [licence MIT](LICENSE). Les données restent soumises aux conditions de PhysioNet.
