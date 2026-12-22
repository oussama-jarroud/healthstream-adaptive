# ADR 2 · Compare independent batch readers

**Problem.** A fast-looking output can hide errors in parsing, grouping or engine configuration.

**Choice.** Use readable CSV for the small interchange file, Pandas as reference, Hadoop Streaming for visible YARN tasks, and native Spark SQL with Parquet read-back. Sequentially feeding grouped counts into Spark would skip testing its inventory parser. A Python UDF would add serialization for a built-in grouping operation.

**Cost.** Three execution paths require an exact comparison. CSV needs a stable schema. Parquet demonstrates a typed output but its metadata overhead can dominate here. Local Spark bounds memory and avoids claiming a second distributed run. Reconsider Spark on YARN and partitioned columnar inputs once waveform workloads justify them. See [Hadoop Streaming](https://hadoop.apache.org/docs/r3.3.6/hadoop-streaming/HadoopStreaming.html) and [Spark Parquet](https://spark.apache.org/docs/3.5.1/sql-data-sources-parquet.html).
