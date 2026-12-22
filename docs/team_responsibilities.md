# Guide de prise en main pour le binôme

## 1. Comprendre le projet en suivant une alarme

Imagine que plusieurs moniteurs transmettent des signaux en continu. Si les calculs prennent plus de temps que l’intervalle entre deux arrivées, les données s’accumulent. À terme, nous voulons mesurer combien de flux peuvent être traités sans retarder les résultats ni manquer trop de véritables alarmes.

Pour commencer, nous disposons de 750 enregistrements historiques. Pour chacun, un moniteur a déclenché une alarme et des experts l’ont annotée. **Les 294 alarmes vraies et les 456 fausses sont les réponses fournies avec les données.** Un futur modèle devra prédire ces réponses à partir des signaux disponibles avant l’alarme.

Le fil conducteur de ce guide est l’enregistrement **a103l**. À la fin, tu sauras lire sa dernière fenêtre de dix secondes, expliquer sa contribution à la ligne `Asystole,0,100` et préparer la première vérification du futur simulateur.

## 2. Démarrer dans VS Code

Si tu découvres le dépôt, ouvre d’abord le [bilan en français](etat_avancement.md), puis le [notebook exécuté](../notebooks/01_healthstream_dataset_exploration.ipynb). Les graphiques et les résultats sont déjà enregistrés. Pour reproduire les calculs, suis les étapes d’installation du [README](../README.md).

Si le dépôt est déjà cloné, vérifie tes modifications avec `git status -sb`. Lorsque ton répertoire de travail est propre, récupère la branche de développement.

```powershell
git fetch origin
git switch feature/data-exploration
git pull --ff-only origin feature/data-exploration
code .
```

Dans VS Code, utilise **Ctrl + P** pour ouvrir un fichier, **Ctrl + Maj + V** pour prévisualiser un Markdown et **Ctrl + J** pour afficher le terminal intégré. Choisis le noyau Python de `.venv` dans le notebook. Toutes les commandes suivantes partent de la racine du projet.

Une fois les dépendances installées, ces trois commandes fonctionnent sans cluster.

```powershell
.venv\Scripts\python -m src.ingestion.inventory
.venv\Scripts\python -m src.processing.batch
.venv\Scripts\python -m pytest -q
```

La première récupère les données et génère le CSV détaillé, tous deux exclus de Git. La deuxième recalcule les effectifs avec Pandas et compare les trois sorties publiées. La troisième vérifie six cas de test. Le lancement effectif de MapReduce et Spark est décrit à la section 6.

## 3. Lire le signal de a103l

```powershell
Get-Content data/raw/training/a103l.hea
Select-String '^a103l,' data/raw/training/ALARMS
$inventaire = Import-Csv data/processed/recording_inventory.csv
$inventaire | Where-Object record_id -eq 'a103l' | Format-List
```

La première ligne de l’en-tête est `a103l 3 250 82500`.

| Valeur | Signification |
|---|---|
| a103l | Identifiant d’enregistrement. Plusieurs enregistrements peuvent concerner le même patient. |
| 3 | Deux dérivations ECG, II et V, et un signal optique PLETH |
| 250 | Nombre de mesures par seconde pour chaque canal |
| 82 500 | Nombre de mesures par canal sur 330 secondes |

Les trois lignes suivantes désignent le même fichier `a103l.mat`. Les paramètres de l’en-tête indiquent à WFDB comment convertir les nombres stockés en valeurs physiques. Le fichier binaire doit être compté une seule fois pour calculer le volume.

Les commentaires indiquent Asystole et False alarm. Le fichier ALARMS contient `a103l,Asystole,0`. La catégorie décrit le type d’alarme du moniteur. Le label indique si l’annotation la confirme. Une autre alarme de la même catégorie peut donc avoir le label 1.

### Exercice 1 · Extraire les dix dernières secondes avant l’alarme

L’alarme se déclenche à 300 secondes. On s’arrête à 300 × 250 = 75 000, borne exclue. Les 7 500 échantillons suivants de chaque canal appartiennent au futur au moment de la décision. Pour lire dix secondes, on remonte de 2 500 échantillons. Copie ce bloc entier dans PowerShell.

```powershell
@'
from pathlib import Path
import pandas as pd
import wfdb

table = pd.read_csv("data/processed/recording_inventory.csv")
row = table.set_index("record_id").loc["a103l"]
assert row.decode_status == "ok"
header = Path("data/raw") / row.relative_header_path
stop = int(row.pre_alarm_samples)
start = stop - 10 * int(row.sampling_frequency)
record = wfdb.read_record(header, layout="uniform", start=start, stop=stop)
print(start, stop)
print(record.signals.values.shape)
print([channel.name for channel in record.metadata.signals])
'@ | .venv\Scripts\python -
```

Sortie vérifiée sur le jeu de données.

```text
72500 75000
(2500, 3)
['II', 'V', 'PLETH']
```

Chaque ligne est un instant et chaque colonne un canal. On obtient donc 7 500 valeurs. D’autres enregistrements ont quatre canaux. Utilise leurs métadonnées pour conserver l’ordre et les unités des signaux.

## 4. Comprendre le code dans l’ordre d’exécution

| Ouvrir dans VS Code | Fonction à rechercher avec Ctrl + F | Ce qu’elle apporte |
|---|---|---|
| [download.py](../src/ingestion/download.py) | fetch et download | Téléchargement par fragments, reprise à l’octet suivant et réutilisation du ZIP |
| [inventory.py](../src/ingestion/inventory.py) | extract et verify_manifest | Contrôle des chemins et comparaison des fichiers avec les empreintes de l’archive |
| [inventory.py](../src/ingestion/inventory.py) | inspect et parse_comments | Association du signal et de son annotation, lecture de la période autorisée |
| [inventory.py](../src/ingestion/inventory.py) | inventory, summarize et build | Construction du CSV et du rapport JSON. Les erreurs gardent une trace et bloquent la suite. |
| [batch.py](../src/processing/batch.py) | counts, prepare et verify | Validation du schéma, préparation des entrées et comparaison des trois sorties |
| [counts.py](../src/processing/counts.py) | map_rows et reduce_rows | Traitement ligne par ligne sur YARN avec la bibliothèque standard Python |
| [spark_counts.py](../src/processing/spark_counts.py) | createOrReplaceTempView et write.parquet | Regroupement SQL puis stockage et relecture du résultat |
| [test_pipeline.py](../tests/test_pipeline.py) | test_inventory_keeps_failures_and_stops_at_alarm | Un signal artificiel contient une valeur manquante avant et une après l’alarme. Une seule doit compter. |

Dans `inspect`, NumPy traite un enregistrement à la fois pour limiter la mémoire utilisée. Le masque `~np.isfinite(x)` repère les valeurs absentes ou infinies. La somme du masque divisée par `x.size` donne leur proportion sur tous les canaux.

Pour chaque canal, `np.ptp(tail, axis=0)` calcule la différence entre maximum et minimum sur les dix dernières secondes. Si toutes les valeurs sont finies et que cette différence vaut zéro, le canal est constant. Observe les deux ECG de [a123l](../results/a123l_pre_alarm.png). Compare avec [a142s](../results/a142s_pre_alarm.png), où PLETH devient constant en cours de fenêtre. Un contrôle sur dix secondes entières peut manquer une interruption partielle.

## 5. Exercice 2 · Retrouver a103l dans le résultat final

```powershell
$inventaire = Import-Csv data/processed/recording_inventory.csv
($inventaire | Where-Object { $_.alarm_type -eq 'Asystole' -and $_.label -eq '0' } | Measure-Object).Count
Select-String '^Asystole,0,' results/pandas.csv,results/mapreduce.csv,results/spark.csv
```

Le filtre retourne 100. Chaque CSV contient `Asystole,0,100`. Voici pourquoi.

1. **Pandas** regroupe les lignes par catégorie et label puis calcule la taille de chaque groupe.
2. **MapReduce** lit la ligne de a103l. Le Mapper émet la clé `Asystole,0`, une tabulation et la valeur 1. Le mot-clé Python `yield` transmet ce résultat immédiatement. Hadoop trie les clés pendant le *shuffle*. Le Reducer additionne les 100 contributions consécutives. Sans tri, `groupby` pourrait couper une même clé en plusieurs groupes.
3. **Spark SQL** exécute `COUNT(*)` avec `GROUP BY alarm_type, label`. Recherche `Exchange` dans le [journal Spark](../results/spark_rerun.txt) pour voir où le moteur redistribue les données entre partitions. Seules les dix lignes finales reviennent au programme Python.

Vérifier uniquement le total de 750 laisserait passer une inversion de deux catégories. La fonction `verify` contrôle chaque clé et chaque effectif. Si tu modifies le CSV, conserve les quatre dernières colonnes dans l’ordre `alarm_type, label, decode_status, error` ou adapte aussi le Mapper, qui les lit par position.

## 6. Comprendre les trois espaces de stockage

| Emplacement | Exemple |
|---|---|
| Disque Windows | `data/raw/training/a103l.hea` |
| Conteneur maître | `/tmp/healthstream-…/raw/a103l.hea` |
| HDFS | `/healthstream/raw/a103l.hea` |

Le [lanceur PowerShell](../infrastructure/hadoop/run.ps1) utilise `docker cp` pour passer du premier espace au deuxième. Le [script Bash](../infrastructure/hadoop/run.sh) utilise `hdfs dfs -put` pour passer du deuxième au troisième. Il relit les fichiers avec `-get` et compare les octets avec `cmp`.

Le NameNode tient la carte des fichiers et des blocs. Les DataNodes stockent les copies. YARN attribue les ressources aux tâches via le ResourceManager et les NodeManagers. Deux répliques ne doublent pas le nombre d’alarmes comptées. Les répliques représentent deux copies du même contenu logique.

Si tu disposes du cluster configuré, vérifie son état avec ces commandes.

```powershell
docker ps --filter name=hadoop
docker exec hadoop-master hdfs dfsadmin -report
docker exec hadoop-master yarn node -list
docker exec hadoop-master hdfs dfs -ls -h /healthstream/raw
docker exec hadoop-master hdfs fsck /healthstream/raw -files -blocks -locations
```

L’[exécution enregistrée](../results/batch.txt) indique deux DataNodes actifs, deux nœuds YARN et deux répliques par bloc. Pour relancer tout le traitement par lots, exécute `pwsh -NoProfile -File infrastructure/hadoop/run.ps1`. Les rapports locaux seront actualisés et les sorties HDFS iront dans un nouveau répertoire.

**Attention au mot Streaming.** Hadoop Streaming sert ici à exécuter des programmes Python MapReduce sur un fichier. Le traitement en continu avec Spark Structured Streaming reste à développer. Spark a lu HDFS en mode `local[2]`, avec deux threads dans le maître. MapReduce a utilisé YARN pour distribuer les calculs.

## 7. Répartition du travail et premier objectif commun

**Responsable du traitement par lots.** Maintenir les données de référence et le schéma, fournir les fenêtres WFDB, vérifier si un regroupement fiable par patient est possible et préparer les comparaisons de modèles.

**Responsable du streaming.** Commencer avec les fichiers locaux. Reproduire la fenêtre de a103l, puis une fenêtre à quatre canaux avec a142s. Préserver l’ordre des échantillons, les unités et les valeurs manquantes. Après cette vérification, préparer le simulateur, le partitionnement Kafka, les fenêtres temporelles et le suivi du retard.

**En commun.** Fixer le format des événements, les limites de latence et les critères de fiabilité avant les essais. Documenter les versions du schéma et des modèles.

### Contrat proposé pour le futur simulateur

Ce contrat décrit le travail à venir. Aucun producteur Kafka ni consommateur temps réel n’est livré dans ce jalon.

| Élément | Convention proposée |
|---|---|
| Identité | Une clé par flux simulé pour préserver l’ordre. Un identifiant stable par événement construit à partir de l’essai, du flux, de la séquence et de la fin de fenêtre. |
| Temps | Séparer position dans le signal, heure prévue de rejeu, heure réelle d’envoi et heure de disponibilité du résultat. |
| Contenu | Version du schéma, fréquence, bornes, noms et unités dans l’ordre, valeurs et masque des données manquantes. Comparer ensuite les tableaux binaires aux références vers des fichiers immuables. |
| Évaluation | Garder la correspondance avec la source à part. Exclure les labels, commentaires, identifiants et valeurs après alarme des entrées du modèle. |
| Sortie future | Identifiant de l’événement, modèle et calibration utilisés, score, qualité, décision, motif de report et temps par étape. En cas de retard ou d’incertitude, conserver l’alarme. |

Le premier test d’intégration sera réussi quand les deux membres obtiendront les mêmes dimensions, le même ordre des canaux, les mêmes positions manquantes et les mêmes valeurs à la précision convenue. Ensuite, renvoyer deux fois le même identifiant devra produire une seule sortie logique. Rejouer un enregistrement cent fois augmente la charge, sans créer de nouveaux patients.

## 8. Résoudre les blocages courants

| Symptôme | Vérification utile |
|---|---|
| Le CSV manque après le clonage | Lancer la création de l’inventaire depuis la racine. Le CSV est exclu de Git. |
| VS Code ne trouve pas WFDB | Vérifier le noyau et exécuter `.venv\Scripts\python -m pip show wfdb`. |
| Un enregistrement est absent de HDFS | Seules quatre paires sont déposées. Les 750 sont accessibles localement après extraction. |
| Docker ne connaît pas hadoop-master | Le clonage ne crée pas les conteneurs. Poursuivre la validation locale puis consulter le [guide d’exécution](run_instructions.md). |
| Les comptes diffèrent | Examiner le rapport d’erreurs, le schéma et les dix groupes. Vérifier que les trois programmes ont utilisé le même inventaire. |
| Le traitement dure plus longtemps que celui de Pandas | Examiner les coûts de démarrage et de transfert. Le CSV de 101 259 octets est trop petit pour conclure sur la montée en charge. |

Pour la prochaine réunion, prépare les résultats des deux exercices et les questions sur le format de rejeu. Nous pourrons ainsi vérifier que les deux parties du projet interprètent les données de la même manière.
