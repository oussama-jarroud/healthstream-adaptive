# Experiments and stopping rules

## What counts as a success

Pre-register minimum genuine recall and false rejection, maximum deferral and P95 delay, and CPU and memory budgets on validation workloads before opening test outcomes. Choose research thresholds with the supervisor and publish a sensitivity grid. These are experimental choices with no clinical standing. No threshold is currently validated.

For each policy report the largest offered stream count for which backlog has no sustained growth, outputs reconcile with inputs and all constraints pass. Test 1, 2, 4, 8 and double until failure, then bracket the boundary. Use the same traces, wall-clock rate, warm-up and measurement interval for every policy. Repeat at least five times, randomizing policy order. Report per-run counts and variability. Flag inconclusive results if intervals overlap the constraints. Include burst and steady arrivals. A stream is a replay identity. State alarms per stream per minute so concurrency has a reproducible meaning.

## Storage and compute

1. Baseline on the same sorted inventory. Count by exact alarm type and binary label. Require equality of keys and counts, including total records. Report host, versions, engine mode, input bytes, storage and output format. Separate submission/startup from job execution when possible. Cold CLI wall times on tiny inputs measure overhead.
2. Scale decoded sample volume by 1×, 4× and 16× within measured free disk and RAM. Use bounded chunks and distinct replay keys. Count unique source recordings separately. Later add a documented small MIMIC subset only to systems tests. Keep label-based metrics limited to adjudicated records.
3. Compare CSV and Parquet on identical typed rows and compression settings. Measure write, full scan, projection, selective filter, file bytes, task count and shuffle bytes. Confirm row counts, nulls and aggregate checksums. Avoid one HDFS file per small window. Inspect skew by key and partition duration before changing partition counts. Distinguish local Spark from executors on YARN, and containers on one laptop from independent machines.
4. Record software, CPU quota, resident memory, storage, Docker limits and background workload. Report startup-inclusive and warm runs separately. Instrument decode, feature extraction, queue wait, serialization, model calls and output. Native SQL lets the optimizer plan grouping. Inspect the exchange in the physical plan. Compare caching only for repeated scans that fit memory.

## Predictive evaluation

Split by patient where a reliable mapping exists, otherwise by recording and disclose unresolved patient overlap. Never split windows across folds. Deduplicate identical source waveforms and keep transformations in their original fold. Reserve a final test partition once. Use training-only preprocessing and internal folds for calibration. Tune policy and compare models on validation. Freeze feature schema, hyperparameters, calibration and resource limits before a single final evaluation. No post-alarm sample may enter an online feature.

Use genuine as positive. Report TP, TN, FP and FN, precision, recall, F1, AUROC, false rejection TN/(TN+FP), Brier loss and reliability curves. Use [Challenge scoring](https://physionet.org/content/challenge-2015/1.0.0/) on a 0–100 scale, 100 × (TP+TN)/(TP+TN+FP+5FN). Report per-category denominators, especially rare genuine flutter/fibrillation. Provide group-bootstrap intervals when groups are available. Never use repeats as independent observations. The hidden challenge test set remains unavailable.

Benchmark common features with majority, logistic, tree and boosting candidates. Include preprocessing, warm-up, batch-one wall time distributions, process CPU seconds, process memory and serialized bytes. Compare CNNs only with the same time cutoff and splits. Report full pipeline time separately from feature-only and prediction-only cost. Do not add individual P95s to estimate end-to-end P95.

## Proposed replay experiment

- Compare always retain, fixed light, fixed heavy, confidence cascade and full adaptive policy. Validate confidence with disjoint calibration data. For an uncertain or overdue event preserve the alarm. Report automated coverage, false suppressions, deferrals, escalations, accepted-only metrics and operational recall counting retained positives. Publish false rejection across all false alarms, counting deferrals as retained. A policy retaining all alarms has zero rejection.
- Stress with seeded missing intervals, repeated constant values, channel loss and noise scaled by training dispersion. Record modality, severity and seed. These are synthetic corruptions of held-out windows. Check calibration and risk by type and degradation. Remove quality, calibration, queue signal and latency guard individually in offline ablations. Keep the preserve-on-failure rule throughout.
- Record event timestamp and replay send timestamp separately. Measure elapsed send-to-durable-result time with synchronized clocks or a common host clock. Report P50/P95/P99, consumed and offered rates, queue lag, timeouts, dropped and duplicate IDs, backpressure and recovery time. Count unresolved events explicitly.
- In an isolated disposable test environment interrupt a worker, restart a consumer from checkpoint and replay duplicate and late events. Reconcile keys and offsets, check idempotent outputs and verify that uncertainty never silently suppresses an alarm. Do not disrupt shared university work.
