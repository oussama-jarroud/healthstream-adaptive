# Follow one alarm through the demo

## 1. Start with the source

Open the first two sections of [the notebook](../notebooks/01_healthstream_dataset_exploration.ipynb). The first code cell finds the repository from the working directory. Python imports functions from src, so the terminal and notebook run the same validation. The original Colab notebook used a fixed /content path, wget, unrestricted extraction, a permissive label parser, a success-only inventory and a browser download. The revised flow keeps its focus on real examples and removes those runtime assumptions.

[download.py](../src/ingestion/download.py) takes a versioned HTTPS URL. The server returned a length of 338,623,761 bytes and supports byte ranges. A single transfer stalled during preparation. Eight I/O threads now request independent 1 MiB ranges. A partial chunk resumes at the current byte count. The server must confirm the requested range. The executor yields results in input order even if requests finish out of order. A temporary file becomes training.zip only after a CRC scan. A cached archive avoids more network traffic. This trades extra local storage for restartability. A single download is simpler on reliable connections.

## 2. Validate before analysis

[inventory.py](../src/ingestion/inventory.py) accepts only names from the flat release layout, rejects duplicate paths and checks existing raw bytes. It reads one ZIP member at a time. CRC checks detect damaged compressed content. SHA256SUMS compares extracted files with the bundled manifest. The manifest travels inside the same archive, so this checks consistency without independently authenticating the publisher.

The discovery function returns sorted .hea paths. A dictionary maps each ALARMS key to its category and numeric label. The inspector verifies the recording name and shared .mat reference, checks the two comments and requests physical samples from WFDB. Naively opening the binary array could ignore offsets, channel order and calibration.

Notebook section 3 prints a real header and a few decoded rows. For a103l the file describes 82,500 frames. The reader stops at index 75,000 exclusive. The array has 75,000 rows and three columns. Float64 values alone occupy 1,800,000 bytes. Memory for waveform decoding scales with one record while the inventory grows with record count. Runtime scales with the total number of decoded values.

A boolean mask identifies nonfinite samples. The range of each channel over the final ten seconds is its maximum minus its minimum. A finite range of zero across all those frames flags a constant trace. Never treat that as a clinical label. A decoding failure keeps the ID and error. A failed validation prevents the normal batch handoff.

## 3. Read the figures

Section 4 uses a cross-tabulation to count every combination of category and expert label. Read horizontal bar lengths within each category. Comparing class totals alone hides categories with very few positives.

Section 5 groups recordings that have both PLETH and ABP. It plots two records of the same alarm type with opposite labels using separate vertical axes and the same time interval. Inspect a123l for constant ECG values. Section 6 distinguishes missing values from constant channels. The groups can overlap. Section 7 explains why repeated replay cannot increase the independent clinical sample size.

## 4. Send a small, checked payload

[batch.py](../src/processing/batch.py) validates the CSV schema, counts groups with Pandas and stages two complete pairs per label. The full inventory stays intact. The [PowerShell entry point](../infrastructure/hadoop/run.ps1) copies those files and the jobs into a unique container directory. The [shell script](../infrastructure/hadoop/run.sh) uploads missing files, checks retrieved bytes with cmp, and captures the live HDFS and YARN state. A different existing file stops the run. Blind overwrites would hide drift.

The NameNode tells readers which workers have each block. A scheduler may place tasks near the data. Confirm placement with fsck and distinguish replica count from logical file count. Containers on the same disk cannot prove independent hardware fault tolerance.

## 5. Compare the computation

[counts.py](../src/processing/counts.py) reads one CSV row at a time. For an Asystole record with label 0 it emits the key Asystole,0 followed by a tab and 1. Hadoop partitions and sorts keys before calling the reducer. Python groupby only combines consecutive keys, which is why the shuffle matters. The reducer sums each group in a single pass. A single reducer keeps ten output rows together. This would become a bottleneck for high-cardinality outputs.

[spark_counts.py](../src/processing/spark_counts.py) registers a DataFrame as a temporary SQL view. COUNT and GROUP BY allow native partial aggregation. Look for Exchange in the printed plan. Writing Parquet triggers execution. Reading that result back tests the file boundary and returns only small totals. The local driver and HDFS paths do not imply remote Spark executors.

Finally verify() sorts all three CSVs and compares column names, types and exact counts. Just checking the grand total could miss swapped labels. Tests use generated fixtures to isolate errors. The laptop run is the separate integration check.
