# ADR 1 · Isolate distributed storage from waveform decoding

**Problem.** Validate distributed storage on limited laptop memory while preserving university practical work.

**Choice.** Keep the archive and all recordings locally. Copy four complete pairs and the entire inventory into a separate HDFS namespace on the existing two-worker installation. Compare downloaded bytes. A local-only workflow cannot show placement. Copying every small file immediately adds many NameNode entries without changing the count experiment.

**Cost.** This duplicates selected bytes and only tests a subset of raw storage. It provides no physical host redundancy. Revisit when benchmarking waveform throughput, then measure partitioned containers of windows against individual files. See [HDFS design](https://hadoop.apache.org/docs/r3.3.6/hadoop-project-dist/hadoop-hdfs/HdfsDesign.html).
