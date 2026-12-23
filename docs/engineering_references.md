# Engineering rationale and reading

The books below are topical reading recommendations based on the project brief. No chapter access or quotation is claimed. The linked technical references and observed runtime behavior guide the implementation.

|Reading topic|Project application and evidence|
|---|---|
|Martin Kleppmann, Designing Data-Intensive Applications, and Tom White, Hadoop: The Definitive Guide|Separate logical bytes from physical replicas and inspect block placement. [HDFS architecture](https://hadoop.apache.org/docs/r3.3.6/hadoop-project-dist/hadoop-hdfs/HdfsDesign.html) and [Streaming tasks](https://hadoop.apache.org/docs/r3.3.6/hadoop-streaming/HadoopStreaming.html).|
|Joe Reis and Matt Housley, Fundamentals of Data Engineering|Keep a source archive, validate manifests and rebuild derived tables. Check sample interpretation against [WFDB I/O](https://wfdb.readthedocs.io/en/latest/io.html) and [PhysioNet](https://physionet.org/content/challenge-2015/1.0.0/).|
|Jules Damji et al., Learning Spark, second edition|Inspect SQL exchange and avoid collecting raw data. Verify [Parquet write and read](https://spark.apache.org/docs/3.5.1/sql-data-sources-parquet.html) on the actual runtime.|
|Gwen Shapira et al., Kafka: The Definitive Guide, and Tyler Akidau, Slava Chernyak and Reuven Lax, Streaming Systems|Future topics include stream keys, offsets, event time, watermarks and late-event policy. Consult [Kafka documentation](https://kafka.apache.org/documentation/) once the team chooses a version.|
|Aurélien Géron, Hands-On Machine Learning, and Gareth James et al., An Introduction to Statistical Learning|Keep all windows of a recording together. Fit transformations inside training folds. Review [scikit-learn leakage guidance](https://scikit-learn.org/stable/common_pitfalls.html) before ML.|
|Chip Huyen, Designing Machine Learning Systems, and Valliappa Lakshmanan, Sara Robinson and Michael Munn, Machine Learning Design Patterns|Plan versioned inference, monitor shifts and measure the whole service alongside isolated model calls. See the [research review](literature_review.md).|
|Robert C. Martin, Clean Code, David Thomas and Andrew Hunt, The Pragmatic Programmer, and John Ousterhout, A Philosophy of Software Design|Separate network transfer, record validation and counting. Make failure states visible and avoid a framework for a single data release.|
|Brett Slatkin, Effective Python, and Luciano Ramalho, Fluent Python|Use context managers for files and generators for mapper output. Sorting by Hadoop makes consecutive grouping possible.|
|Martin Fowler, Refactoring, and Titus Winters, Tom Manshreck and Hyrum Wright, Software Engineering at Google|Protect behavior with small fixtures, test the actual integration separately and run formatting checks after changes.|
