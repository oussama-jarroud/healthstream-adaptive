# Risk-Constrained Adaptive Machine Learning Inference for Large-Scale Physiological Data Streams

An alarm on a bedside monitor creates a decision deadline. A more expensive classifier may resolve ambiguous signals but can also delay the next alarm in a queue. The question for this two-student research prototype is how many concurrent replay streams can sustain their offered rate under explicit constraints on genuine alarm recall, false alarm rejection, P95 latency, deferral, CPU and memory.

The observation is one alarm recording. The positive class is a genuine alarm. A missed genuine alarm is a false negative. The proposed actions are accept a validated prediction, escalate, or retain the original alarm and mark uncertainty. Low quality, unavailable models, timeouts and overload must never by themselves cause suppression. All outputs are offline research data. Nothing connects to clinical equipment.

The [Challenge training release](https://physionet.org/content/challenge-2015/1.0.0/) supplies labels. The [MIMIC-III Waveform Database](https://physionet.org/content/mimic3wdb/1.0/) could later provide larger ingestion workloads after a subset is documented. Do not transfer labels between them. A replay is a systems experiment, never a new independent patient.

The falsifiable hypothesis is that a policy using quality, calibrated confidence and queue state can sustain more streams than the best feasible fixed model at matched constraints. No improvement or novelty is presumed. A simple fixed model wins if equivalent within uncertainty and cheaper to operate. See [prior evidence](literature_review.md) and [protocol](experimental_protocol.md).
