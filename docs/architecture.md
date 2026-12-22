# Wednesday architecture

The batch job answers one testable question. Do three execution engines count exactly the same recordings by alarm category and label?

```text
PhysioNet training.zip
  → local raw training directory, checked against the ZIP and SHA256SUMS
  → Python WFDB reader, one recording at a time
      ├─ notebook plots and quality report
      └─ recording_inventory.csv, one row per header
          ├─ Pandas on Windows → CSV
          └─ HDFS /healthstream/processed
              ├─ Hadoop Streaming on YARN → grouped text → CSV
              └─ Spark SQL local[2] → HDFS Parquet → CSV
  → exact comparison against the local inventory
```

Four selected header/waveform pairs also go to /healthstream/raw for storage inspection. Only the inventory enters the count jobs. MapReduce and Spark read the same input independently. Hadoop Streaming is the Hadoop utility for running mapper and reducer programs over standard input and output during a **batch** job.

## What the containers do

- The master NameNode tracks paths and block locations. The SecondaryNameNode creates metadata checkpoints. It is not an automatic standby.
- The two worker DataNodes store block replicas. A tiny file occupies one logical block with its actual payload size. A second copy protects against a single worker loss but consumes extra storage. These containers share a physical machine. HDFS capacity totals can count the same underlying virtual disk twice.
- YARN's ResourceManager schedules work and the two NodeManagers launch containers. A registered worker can remain idle when one input split is enough.
- Spark uses two local task threads in the master container and connects to HDFS through Hadoop configuration. It does not use YARN executors in this demo. Grouping exchanges partial counts across partitions. We limit shuffle partitions for a ten-group output and read only the aggregates into Python.

See [run instructions](run_instructions.md) for evidence and recovery, [decisions](decisions/001-batch.md) for trade-offs and [progress](wednesday_progress.md) for actual execution status.

## Future boundary

Historical replay → Kafka keyed by simulated stream → Structured Streaming → quality and inference → retain, escalate or defer → monitoring. Only the recording input contract exists today. There is no live replay, queue, deployed model or controller. The [team handoff](team_responsibilities.md) defines how to build a first replay without depending on model selection.
