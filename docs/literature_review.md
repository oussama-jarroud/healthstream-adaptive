# Evidence for the research question

Targeted review, 14 December 2026. I searched by identifier and title, then by ICU alarm reduction, physiological early exits, signal quality, selective risk control, workload-aware cascades and latency-constrained healthcare IoT scheduling. This is a selected set of primary studies, not a systematic review. The links identify the evidence used. Indexed passages were available for some papers even when the full article did not open. “Unverified” below means no author statement on limitations could be confirmed from the accessible text.

## Alarm data, classification and deployment

### [The PhysioNet/Computing in Cardiology Challenge 2015: Reducing False Arrhythmia Alarms in the ICU](https://pubmed.ncbi.nlm.nih.gov/27331073/)
Gari D. Clifford, Ikaro Silva, Benjamin Moody, Qiao Li, Danesh Kella, Abdullah Shahin, Tristan Kooistra, Diane Perry and Roger G. Mark, September 2015. [Competition specification and results](https://physionet.org/content/challenge-2015/1.0.0/).

- Problem and evidence. Entrants distinguished genuine alarms from artifacts on multi-signal ICU segments. Of 1,250 segments, 750 were public and 500 held back. Winning official scores were 81.39 in real time and 85.04 with retrospective information.
- Author caveat. The organizers warn that sampled alarm frequencies may differ from individual sites and devices. Article access was partial.
- Our reading. We use the same binary task and asymmetric penalty. Our validation split and processing capacity experiment answer different questions from hidden-test ranking.

### [ICU Cockpit: a platform for collecting multimodal waveform data, AI-based computational disease modeling and real-time decision support in the intensive care unit](https://pubmed.ncbi.nlm.nih.gov/35552418/)
Jens Michael Boss, Gagan Narula, Christian Straessle, Jan Willms, Jan Azzati, Dominique Brodbeck, Rahel Luethy, Susanne Suter, Christof Buehler, Carl Muroi, David Jule Mack, Marko Seric, Daniel Baumann and Emanuela Keller, 14 June 2022 issue.

- Problem and evidence. A service network connects ICU monitors to persistent storage, online algorithms and visualization. The authors report over 89 billion points across 979 patients and 200 signals.
- Author limitations unverified. [Abstract and indexed passages](https://pmc.ncbi.nlm.nih.gov/articles/PMC9196701/) were accessible.
- Our reading. Multimodal stream integration already has clinical precedent. Our replay will isolate inference demand. Stored point count cannot predict our alarm throughput.

### [Reduction of false alarms in the intensive care unit using an optimized machine learning based approach](https://doi.org/10.1038/s41746-019-0160-7)
Wan-Tai M. Au-Yeung, Ashish K. Sahani, Eric M. Isselbacher and Antonis A. Armoundas, 5 September 2019.

- Problem and evidence. The authors combined physiological features, signal quality indices, feature selection and random forests for Challenge 2015. Their hidden real-time score was 83.08.
- Author limitations unverified from the accessible [article passages](https://www.nature.com/articles/s41746-019-0160-7).
- Our reading. Quality features and RF are established comparators. Reproducing this score would require the same features and test access. We also measure cost per event.

### [A contrastive learning approach for ICU false arrhythmia alarm reduction](https://doi.org/10.1038/s41598-022-07761-9)
Yuerong Zhou, Guoshuai Zhao, Jun Li, Gan Sun, Xueming Qian, Benjamin Moody, Roger G. Mark and Li-wei H. Lehman, 18 March 2022.

- Problem and evidence. A Siamese encoder uses a discriminative constraint and rule-derived embeddings on Challenge 2015 waveforms. The authors report 84.47 in the real-time event and 96% true alarm detection.
- Author caveat. The paper identifies long sequences, few labeled examples and imbalance as barriers to deep learning. Access via [publisher excerpts](https://www.nature.com/articles/s41598-022-07761-9).
- Our reading. This supports testing representation choice later. It does not establish the cost benefit of escalation from a smaller model.

### [Reducing False Alarm Rates and Workload in ICUs by Improving Arrhythmia Detection Algorithms of Patient Monitoring Systems](https://pmc.ncbi.nlm.nih.gov/articles/PMC12743425/)
Jiyoon Oh, You Rim Kim, Yong Ju Lee, Dae Keun Jeon, Ji Soo Choi and Won Seuk Jang, 5 December 2025. [Publication record](https://pubmed.ncbi.nlm.nih.gov/41346076/).

- Problem and evidence. Investigators revised monitor noise detection between two ICU trials with 17 and 11 participants. The investigational monitor’s false alarm rate went from 71.75% to 27.61%.
- Author limitations unverified from indexed article sections.
- Our reading. Noise handling is relevant. These separate cohorts and nurse workload measures cannot validate our CPU demand or genuine-alarm recall. A monitor's false alarm fraction differs from the fraction of false alarms correctly rejected.

## Inference and risk

### [INFaaS: Automated Model-less Inference Serving](https://www.usenix.org/conference/atc21/presentation/romero)
Francisco Romero, Qian Li, Neeraja J. Yadwadkar and Christos Kozyrakis, July 2021.

- Problem and evidence. Dynamic model and hardware selection with autoscaling tackles changing inference demands. [AWS experiments](https://www.usenix.org/system/files/atc21-romero.pdf) include ImageNet and WMT16 model families. The authors report 1.3× throughput relative to serving baselines.
- Author limitations unverified from the abstract and available PDF passages.
- Our reading. Retain a model-independent serving contract. Cloud throughput ratios cannot transfer to a single laptop or provide a class-specific recall bound.

### [CascadeServe: Unlocking Model Cascades for Inference Serving](https://arxiv.org/abs/2406.14424)
Ferdi Kossmann, Ziniu Wu, Alex Turk, Nesime Tatbul, Lei Cao and Samuel Madden, 20 June 2024 preprint.

- Problem and evidence. Offline plans choose cascades, placement and batching for different request rates. The [paper](https://arxiv.org/html/2406.14424v1) illustrates BERT on Sentiment-140 and reports a factor of 2–3 lower cost at most evaluated latency/accuracy points.
- Author assumption. Each candidate supplies a certainty measure. The paper discusses lowering accuracy under load. Access to HTML sections.
- Our reading. Load-aware cascades are direct prior work. We will compare fixed and adaptive routing under a separate genuine-alarm constraint. Overload may force deferral and preservation, never suppression.

### [DCentNet: Decentralized Multistage Biomedical Signal Classification using Early Exits](https://arxiv.org/abs/2502.17446)
Xiaolin Li, Binhua Huang, Barry Cardiff and Deepu John, 31 January 2025 preprint.

- Problem and evidence. Early exits move ECG computation onto wearable devices. [MIT-BIH ECG and board experiments](https://arxiv.org/pdf/2502.17446) include a one-exit configuration reporting 94.54% less wireless transmission and 21% lower complexity.
- Author limitations unverified from abstract and PDF excerpts.
- Our reading. Adaptive physiological inference is established. Our unit is an alarm window with multiple modalities, and our proposed routing spans interchangeable models instead of intermediate network layers.

### [False Sense of Safety in Selective Signal Classification: Auditing Bound Tightness and Exchangeability for Risk Control](https://arxiv.org/abs/2606.15153)
Jingwen Zhou and Mingzhe Wang, 13 June 2026 preprint.

- Problem and evidence. The authors compare naive and statistically bounded acceptance rules using simulation, anomalous sound and image forensics. They report budget overruns in 9–30% of grouped deployment trials even for certified rules.
- Author caveat. Exchangeability can fail across unseen groups. Conservative group thresholds reduce coverage. Abstract access.
- Our reading. We need stress tests for shifts and group leakage. Selective error among accepted events alone cannot guarantee recall over all genuine alarms.

### [Clinical risk-aware reinforcement learning for latency-constrained healthcare IoT scheduling](https://www.nature.com/articles/s41598-026-68894-9)
Jawaher Abdullah Bin Jumah, Hyder Osman Mirghani, Saad Alateeq, Muidh Awadh Algahtani, Bushra Yousef Althubyani, Naif Alsaadi, Aisha Abdallah and Malik Bader Alazzam, 3 September 2026.

- Problem and evidence. A risk estimator and deadline predictor guide constrained reinforcement learning in an edge/cloud simulation. The data statement names MIT-BIH Arrhythmia and PTB-XL. The authors report 23–48% lower end-to-end latency across studied configurations.
- Author limitations. Simulation may miss sensor noise, interference and network instability. They describe single-dataset risk-model training and identify joint sensor reliability and risk as future work. Access via publisher sections including discussion.
- Our reading. Risk and deadline scheduling already overlap substantially with our idea. The reported coverage is not a test of false suppression on Challenge 2015. We should compare a simple deadline policy before considering learned scheduling.

## Novelty assessment

No priority claim is justified. A testable contribution would be a reproducible comparison on identical replay traces of the highest sustainable concurrency for fixed models, confidence routing and quality plus load routing. Publish failures as well as feasible operating points. Report the cost of preserving uncertain events so that deferring everything cannot win. The studies use incompatible workloads, denominators and hardware, so their numbers do not form a single leaderboard.
