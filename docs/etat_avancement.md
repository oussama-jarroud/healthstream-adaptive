# État d’avancement de HealthStream-Adaptive

**Jalon du 16 décembre 2026 · Traitement par lots**

Nous avons vérifié qu’à partir des annotations de PhysioNet, trois chaînes de traitement indépendantes produisent exactement les mêmes dix effectifs. Ce résultat valide le comptage et le transfert des données. Il reste à mesurer la capacité du système sous charge et à évaluer la classification automatique des alarmes.

## 1. Périmètre du jalon

| Composant | État | Preuve ou limite |
|---|---|---|
| Ingestion et contrôle des fichiers | Terminé | [Rapport JSON](../results/summary.json) et [rapport d’erreurs](../results/decode_errors.csv) |
| Exploration des signaux | Terminée | [Notebook exécuté](../notebooks/01_healthstream_dataset_exploration.ipynb), six cellules de code et quatre graphiques |
| Stockage HDFS | Validé sur un sous-ensemble | Quatre paires de fichiers et l’inventaire des 750 enregistrements |
| MapReduce | Exécuté sur YARN | Deux tâches Map et une tâche Reduce |
| Spark SQL | Exécuté en mode local | Deux threads, lecture HDFS, écriture et relecture Parquet |
| Validation croisée des résultats | Terminée | Dix groupes identiques pour les trois moteurs et le fichier ALARMS |
| Étude bibliographique | En cours | [Dix publications examinées](literature_review.md), avec accès partiel à certains textes |
| Spark distribué sur YARN, tolérance aux pannes et montée en charge | Non testés | À évaluer sur des volumes plus importants |
| Modèles, flux Kafka et stratégie adaptative | Planifiés | Aucune performance prédictive ou temps réel mesurée |

## 2. Du signal brut à l’inventaire

Le [module de téléchargement](../src/ingestion/download.py) récupère l’archive publique [PhysioNet Challenge 2015](https://physionet.org/content/challenge-2015/1.0.0/) par fragments pour permettre la reprise en cas de coupure. L’archive pèse 338 623 761 octets. Les fichiers extraits occupent 433 312 011 octets.

Le [module de validation](../src/ingestion/inventory.py) contrôle les CRC du ZIP, les empreintes SHA-256 du manifeste fourni et la cohérence entre les index et les fichiers. Chaque enregistrement associe un en-tête .hea à un fichier .mat contenant les signaux. Les commentaires de l’en-tête doivent correspondre aux annotations de ALARMS. Le code 1 désigne une alarme vraie, le code 0 une fausse alarme.

Le traitement conserve une ligne par enregistrement dans `data/processed/recording_inventory.csv`. Une erreur de décodage laisse une trace dans le rapport et bloque la suite du traitement. Les 750 enregistrements ont été décodés sans erreur.

### Pourquoi s’arrêter à 300 secondes ?

L’alarme intervient à la cinquième minute. Sur les 750 enregistrements, 375 se terminent à cet instant et 375 continuent pendant 30 secondes. Pour étudier ce qui serait disponible au déclenchement de l’alarme, WFDB lit les 75 000 premiers échantillons de chaque canal à 250 Hz. Cette limite exclut les données futures de l’analyse.

### Ce que montrent les graphiques

![Deux contrôles de qualité des signaux](../results/quality.png)

Sur 206 100 000 valeurs, 3 160 622 sont non finies, soit 1,53 %. Au moins une valeur non finie apparaît dans 108 enregistrements. Dans 59 enregistrements, un canal au moins reste constant sur les dix dernières secondes. Les deux groupes peuvent se recouper.

L’exemple [a123l](../results/a123l_pre_alarm.png) montre deux tracés ECG constants alors que leurs valeurs sont numériques. Le contrôle des seules valeurs manquantes passerait à côté de cette observation. Dans [a142s](../results/a142s_pre_alarm.png), le canal PLETH devient constant en cours de fenêtre. Le test sur dix secondes entières peut donc manquer des interruptions partielles. Ces observations ne déterminent pas le diagnostic.

## 3. Ce qui a été exécuté sur le cluster

Le [script PowerShell](../infrastructure/hadoop/run.ps1) prépare les entrées depuis Windows et lance le [script Bash](../infrastructure/hadoop/run.sh) dans le conteneur maître. Les deux conteneurs de travail fournissent les DataNodes HDFS et les NodeManagers YARN.

| Chemin HDFS | Contenu |
|---|---|
| `/healthstream/raw` | En-têtes et signaux de a103l, a104s, a142s et a161l |
| `/healthstream/processed` | Inventaire complet de 101 259 octets |
| `/healthstream/results` | Sorties MapReduce et fichiers Parquet par exécution |

Les neuf fichiers d’entrée ont été relus et comparés octet par octet aux copies locales. Avant la création des résultats, HDFS a déclaré neuf blocs sains, deux répliques par bloc et aucun bloc manquant ou corrompu. Les deux travailleurs partagent le même ordinateur. Une panne de l’hôte reste un risque commun.

Le [Mapper](../src/processing/counts.py) ignore l’en-tête du CSV puis émet une unité pour chaque paire catégorie et label. Hadoop trie les clés et le Reducer additionne les unités. Les compteurs montrent 751 lignes lues, 750 observations et 10 groupes. Les deux tâches Map ont été exécutées sur des nœuds qui possédaient les données.

La [requête Spark SQL](../src/processing/spark_counts.py) applique un GROUP BY sur ces mêmes colonnes. Le programme relit les résultats Parquet avant de les exporter. Le [contrôle Python](../src/processing/batch.py) recalcule la référence et compare chaque ligne après tri.

## 4. Résultats vérifiés

| Catégorie | Fausses | Vraies | Total |
|---|---:|---:|---:|
| Asystolie | 100 | 22 | 122 |
| Bradycardie extrême | 43 | 46 | 89 |
| Tachycardie extrême | 9 | 131 | 140 |
| Flutter ou fibrillation ventriculaire | 52 | 6 | 58 |
| Tachycardie ventriculaire | 252 | 89 | 341 |
| **Total** | **456** | **294** | **750** |

Seules six alarmes vraies appartiennent à la catégorie flutter ou fibrillation ventriculaire. Il faudra donc indiquer le nombre d’exemples par catégorie lors de l’évaluation des modèles et tenir compte de l’incertitude sur les petits groupes.

| Moteur | Durée observée | Périmètre |
|---|---:|---|
| [Pandas](../results/pandas.csv) | 0,058 s | Lecture locale, contrôle, regroupement et export |
| [MapReduce](../results/mapreduce.csv) | 108,879 s | Soumission et exécution sur YARN |
| [Spark SQL](../results/spark.csv) | 99,700 s | Démarrage, traitement local, écriture et relecture Parquet |

Le [journal initial](../results/batch.txt) contient une pause entre deux sessions. Nous avons écarté le premier chronométrage Spark et retenu [la seconde exécution continue](../results/spark_rerun.txt). Chaque durée correspond à une observation avec des coûts de démarrage et d’accès aux fichiers différents. Ce petit inventaire ne permet pas d’établir quel moteur sera le plus rapide à grande échelle.

Environnement du jalon — Windows 11, Intel Core i5-1135G7, huit processeurs logiques, 7,75 Gio de mémoire utilisable et 3,7 Gio partagés dans Docker. Python 3.13.7 sur l’hôte, Python 3.10.12 dans les conteneurs, Hadoop 3.3.6 et Spark 3.5.1.

## 5. Vérifier le travail dans VS Code

**Vérification de l’installation.** Sur le même ordinateur, un nouvel environnement Python 3.13 isolé a été créé à partir de requirements.txt. La vérification des dépendances et les six tests ont réussi. Le notebook a reconstruit l’inventaire depuis une copie de l’archive locale. Les trois CSV enregistrés ont été vérifiés à nouveau sur les 750 lignes. Cette vérification ne couvre pas l’installation du cluster sur un autre ordinateur.

À partir de la racine du dépôt, suivre [l’installation du README](../README.md) puis ouvrir le notebook. Dans le terminal PowerShell, utiliser les commandes suivantes pour vérifier les sorties enregistrées et les tests.

```powershell
.venv\Scripts\python -m src.ingestion.inventory
.venv\Scripts\python -m src.processing.batch
.venv\Scripts\python -m pytest -q
```

Les trois lignes de comparaison doivent chacune indiquer 750 enregistrements. Les six tests couvrent la découverte des fichiers, les annotations, l’intégrité, les erreurs de décodage, la limite temporelle et l’agrégation. Pour montrer le stockage et les services en direct sur le cluster configuré, exécuter les commandes suivantes.

```powershell
docker exec hadoop-master yarn node -list
docker exec hadoop-master hdfs dfs -ls -h /healthstream/raw /healthstream/processed
docker exec hadoop-master hdfs fsck /healthstream/raw -files -blocks -locations
docker exec hadoop-master hdfs dfs -ls -R /healthstream/results
```

## 6. Prochaines étapes du binôme

- **Responsable du traitement par lots** — étudier les possibilités de regroupement par patient, définir les partitions d’entraînement et comparer plusieurs modèles sur les mêmes fenêtres avant alarme.
- **Responsable du streaming** — reproduire une fenêtre de signal à partir de l’inventaire, vérifier sa fidélité, puis instrumenter Kafka et Spark Structured Streaming.
- **Travail commun** — fixer les seuils de rappel des alarmes vraies, de latence P95 et de report des décisions. Comparer ensuite les modèles fixes au routage adaptatif sur les mêmes flux simulés.

La répétition d’un signal augmente la charge de calcul sans ajouter de patient indépendant. Toute décision incertaine devra conserver l’alarme initiale. La nouveauté scientifique et le gain de capacité restent à démontrer.
