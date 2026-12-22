# Wednesday progress · 16 December 2026

**Demonstrated result.** All three engines returned the same ten counts. A separate check against the original training/ALARMS file confirmed every group. The distributed work here is storage and batch counting. Waveform decoding ran locally.

## Live demonstration in about seven minutes

Open PowerShell in the project root. Keep the [executed notebook](../notebooks/01_healthstream_dataset_exploration.ipynb), [architecture](architecture.md) and [batch log](../results/batch.txt) open. Use the saved graphs first so the audience need not wait for JVM startup. Commands below only read existing evidence.

1. **Question and design, 45 seconds.** Show the batch diagram. Ask how many streams we could eventually handle while preserving genuine alarms and meeting latency limits. Today's milestone is a reproducible way to check the same data across engines.
2. **Source and labels, 60 seconds.** Show the cached [PhysioNet release](https://physionet.org/content/challenge-2015/1.0.0/), its checks in section 2 of the notebook and one complete pair. The header has one line per channel referencing the same .mat file. Its comments agree with label 0 in ALARMS.

```powershell
git status -sb
Get-Item data/raw/training.zip, data/raw/training/a103l.* | Select-Object Name,Length
Get-Content data/raw/training/a103l.hea
Select-String '^a103l,' data/raw/training/ALARMS
```

3. **Signals and quality, 90 seconds.** Show notebook sections 3–6. The first record lasts 330 seconds. At 250 Hz use frames 0 through 74,999. Compare [a142s](../results/a142s_pre_alarm.png) with [a123l](../results/a123l_pre_alarm.png). Both have the same category. The second example has flat ECG leads with finite values. Show [quality](../results/quality.png) and [imbalance](../results/alarm_types.png). Only six genuine flutter/fibrillation examples are available.
4. **Inventory, 45 seconds.** Show the one-row-per-header contract, count and [summary](../results/summary.json). The error report has just a header.

```powershell
$inventory = Import-Csv data/processed/recording_inventory.csv
$inventory.Count
$inventory | Select-Object -First 1 | Format-List
$inventory | Group-Object label,decode_status | Format-Table Count,Name
Get-Content results/decode_errors.csv
```

5. **HDFS and YARN, 90 seconds.** Run these commands with Docker Desktop active. Point out that the NameNode tracks locations, both DataNodes store copies, and YARN allocates compute separately. The [saved run](../results/batch.txt) includes byte comparisons, sizes, locations and resource reports if the laptop is offline.

```powershell
docker exec hadoop-master hdfs dfsadmin -report | Select-String 'Live datanodes|Hostname|Missing blocks'
docker exec hadoop-master yarn node -list
docker exec hadoop-master hdfs dfs -ls -h /healthstream/raw /healthstream/processed
docker exec hadoop-master hdfs fsck /healthstream/raw -files -blocks -locations
```

6. **Processing, 60 seconds.** Show that Hadoop read 751 lines including the CSV header, emitted 750 rows, shuffled ten keys and wrote ten aggregates. Spark SQL read the HDFS inventory separately and wrote Snappy Parquet. The final command recomputes the reference and checks each saved CSV.

```powershell
Select-String 'Data-local map tasks|Map input records|Map output records|Reduce output records|completed successfully|master local|matched 750' results/batch.txt
docker exec hadoop-master hdfs dfs -ls -R /healthstream/results
Import-Csv results/spark.csv | Format-Table
.venv\Scripts\python -m src.processing.batch
```

7. **Research and handoff, 30 seconds.** Open the [review](literature_review.md) at CascadeServe and healthcare scheduling. Adaptive inference already exists. The proposed test is whether quality, confidence and load together improve sustainable concurrency under explicit constraints. An uncertain or overdue decision must preserve the alarm. No such controller has been evaluated here.

## Verified facts

|Category|False|Genuine|Total|
|---|---:|---:|---:|
|Asystole|100|22|122|
|Bradycardia|43|46|89|
|Tachycardia|9|131|140|
|Ventricular flutter/fibrillation|52|6|58|
|Ventricular tachycardia|252|89|341|
|Total|456|294|750|

- **Completed and executed.** ZIP size 338,623,761 bytes. Extracted payload 433,312,011 bytes across 750 headers, 750 waveform files and five indexes or manifests. CRCs, bundled SHA-256, header references, RECORDS and ALARMS passed. All 750 decoded. There are 375 recordings of each duration and 252 three-channel and 498 four-channel records. The [dictionary](data_dictionary.md) describes the CSV.
- **Quality.** Across 206,100,000 pre-alarm channel values, 3,160,622 were nonfinite (1.53%). 108 records had at least one such value. 59 had a channel constant for the full last ten seconds. These groups may overlap.
- **Storage.** Four complete pairs (a103l, a104s, a142s, a161l) plus the full 101,259-byte inventory passed read-back comparison. Before job outputs, fsck reported nine healthy blocks, 2,307,216 logical bytes, average replication 2.0, zero missing and zero corrupt blocks. The 1.97 TB configured capacity sums virtual volumes sharing one host. Do not treat it as physical disk space.
- **Engines.** Hadoop 3.3.6 job job_1797288248496_0001 ran two data-local maps and one reducer on YARN. Spark 3.5.1 used local[2] in hadoop-master. [Pandas](../results/pandas.csv), [MapReduce](../results/mapreduce.csv) and [Spark](../results/spark.csv) agree on all keys and values.
- **Checks.** Six pytest cases passed, zero failed. Ruff check and format verification passed. The saved notebook has six executed code cells, four figures and no cell errors.

## Timing and limits

Windows 11, Intel Core i5-1135G7, eight logical processors, about 7.75 GiB usable host RAM. Docker 29.10.1 reported 3.699 GiB shared by the containers. Host Python 3.13.7, WFDB 6.3.0, Pandas 2.3.3, container Python 3.10.12 and OpenJDK 8. The [startup snapshot](../results/startup.txt) and batch log preserve the runtime evidence.

Pandas took 0.058 s for local CSV read, validation, grouping and export. Hadoop Streaming took 108.879 s including submission. The first Spark wall clock crossed the two-day session boundary. Discard its 2005-minute figure. The [uninterrupted Spark rerun](../results/spark_rerun.txt) took 99.700 s including startup, Parquet write and read-back. Its ten counts matched again. These are single observations with different I/O and startup costs on a tiny table. No speedup or sustainable capacity follows from them.

## Scope and next steps

- **Partial coverage.** The initial ten-paper review records access limits. Full texts were unavailable for some entries. HDFS raw storage covers four examples. The entire public inventory was counted.
- **Untested.** Colab, a clean installation on another machine, Spark executors on YARN, repeated-load performance and fault recovery. Patient-level grouping remains unresolved.
- **Planned after Wednesday.** The batch owner can investigate patient grouping and feature baselines. The streaming owner can validate a replay window against WFDB using the [handoff contract](team_responsibilities.md). Together define risk and latency limits before experiments. ML, Kafka, deep learning, the adaptive controller and dashboards are outside this demo.

For a full rerun follow [run instructions](run_instructions.md). See the [walkthrough](code_walkthrough.md) for what each stage does and why. Keep the original evidence before regenerating results if you need the exact times above.
