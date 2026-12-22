# Reproduce the Wednesday demo

Run from the repository root in PowerShell. Keep the existing Python environment for the demonstration. The tested laptop uses Windows 11, PowerShell, Python 3.13.7 and a project .venv created with --system-site-packages to reuse installed scientific libraries. The commands below use explicit paths so no activation policy change is needed.

## 1. Check the checkout and Python

```powershell
git status -sb
py -0p
if (-not (Test-Path .venv\Scripts\python.exe)) {
    py -3.13 -m venv .venv
}
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest -q
.venv\Scripts\ruff check src tests notebooks
.venv\Scripts\ruff format --check src tests notebooks
```

Skip installation when using the prepared environment offline. The requirements pin direct versions. A new isolated environment may resolve different transitive versions.

## 2. Rebuild local results

```powershell
.venv\Scripts\python -m src.ingestion.inventory
Get-Content results/summary.json
Import-Csv data/processed/recording_inventory.csv | Select-Object -First 3
```

This includes the download on first use. Allow room for range files, the ZIP, extracted training files and derived outputs. Resume an interrupted network transfer with the same command. Do not start two downloads at once. If validation fails, inspect the error report and preserve the affected files outside data/raw/training before restoring a clean copy. A changed upstream archive needs explicit review of byte length, filename rules and checksum manifest.

Open notebooks/01_healthstream_dataset_exploration.ipynb in VS Code, select .venv and Run All. It rebuilds the same inventory so the previous terminal rebuild is optional. The saved notebook can also be viewed offline. For terminal execution use

```powershell
$env:PATH = "$PWD\.venv\Scripts;$env:PATH"
.venv\Scripts\python -m nbconvert --execute --to notebook --inplace --ExecutePreprocessor.timeout=600 --ExecutePreprocessor.kernel_name=python3 notebooks/01_healthstream_dataset_exploration.ipynb
```

On Colab, upload the current source tree including src, requirements and the notebook. Change to its root with %cd, run %pip install -r requirements.txt, restart the runtime if requested and run the notebook from the root. A notebook alone lacks the modules. Copy results and data/processed/recording_inventory.csv back before the runtime expires. Docker commands belong on the laptop. Colab compatibility is untested.

## 3. Check existing Docker infrastructure

```powershell
docker desktop start
docker ps -a --filter name=hadoop
docker network inspect hadoop
docker start hadoop-master hadoop-slave1 hadoop-slave2
docker exec hadoop-master jps
docker exec hadoop-slave1 jps
docker exec hadoop-slave2 jps
```

Only if HDFS and YARN daemons are absent in the existing containers run the inspected startup script and give it time to finish.

```powershell
docker exec hadoop-master bash start-hadoop.sh
docker exec hadoop-master hdfs dfsadmin -report
docker exec hadoop-master hdfs dfsadmin -safemode get
docker exec hadoop-master yarn node -list
```

Look for NameNode and ResourceManager on master and DataNode and NodeManager on each worker. Expect two live storage nodes, two running YARN nodes and safe mode OFF. If a service is missing, inspect its logs before restarting just that service.

```powershell
docker exec hadoop-master bash -c 'ls -lt "$HADOOP_HOME/logs" | head'
docker exec hadoop-slave1 bash -c 'ls -lt "$HADOOP_HOME/logs" | head'
docker exec hadoop-master hdfs --daemon start namenode
docker exec hadoop-master yarn --daemon start resourcemanager
docker exec hadoop-slave1 hdfs --daemon start datanode
docker exec hadoop-slave1 yarn --daemon start nodemanager
```

Use the relevant start line only for a confirmed absent process. Substitute hadoop-slave2 for the second worker. Never format the NameNode, recreate containers or force safe mode off. A missing Docker engine pipe means Desktop is unavailable. Wait for Linux containers to finish starting and retry docker ps.

## 4. Upload and run the two jobs

Use PowerShell 7 from the root. The three existing containers use elmendili/bigdata-hadoop:first. The master has Hadoop 3.3.6 and Spark 3.5.1. The workers have Python 3.10.12. No host Java or PySpark installation is required.

```powershell
pwsh -NoProfile -File infrastructure/hadoop/run.ps1
.venv\Scripts\python -m src.processing.batch
docker exec hadoop-master hdfs dfs -ls -h /healthstream/raw
docker exec hadoop-master hdfs dfs -du -h /healthstream/raw
docker exec hadoop-master hdfs fsck /healthstream/raw -files -blocks -locations
docker exec hadoop-master hdfs dfs -ls -R /healthstream/results
```

The script reads the full CSV, stages four waveform pairs and submits the jobs sequentially. It keeps existing HDFS inputs, compares bytes and uses a unique output directory for each run. Local evidence files in results are regenerated. Each run also leaves a small staging folder under data/processed and /tmp in the master. Review disk use before repeated runs.

If byte comparison fails, inspect both copies and choose a new project namespace for changed inputs. If a job fails, read results/batch.txt and check the application using docker exec hadoop-master yarn application -list -appStates ALL. Do not present old CSVs as a successful rerun. Require a completed current log and all three equality messages. For Wednesday, display saved evidence first and rerun only when time allows.
