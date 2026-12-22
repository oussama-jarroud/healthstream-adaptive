# Inventory contract

data/processed/recording_inventory.csv uses UTF-8, a header row, comma delimiters and one row per discovered header in sorted order. Paths use forward slashes relative to data/raw. Empty fields are unavailable. An invalid row may have partially filled metadata. The final four fields are positional in the Hadoop mapper, so coordinate changes with tests and the consumer.

|Field|Meaning|
|---|---|
|record_id|Case-sensitive WFDB stem. It identifies a recording, never assume a patient ID.|
|relative_header_path|Path to the .hea text file.|
|relative_signal_path|Path to the shared .mat file named by every channel.|
|sampling_frequency|Frames per second in the header.|
|num_signals|Number of channels per frame.|
|num_samples|Full frame count per channel including any retrospective segment.|
|duration_seconds|Full frame count divided by frequency.|
|pre_alarm_samples|Exclusive end frame, 300 times the sample rate.|
|signal_names|Channel labels separated by a vertical bar, in storage order. ECG leads include II and V. PLETH is optical pulse, ABP arterial pressure, RESP respiration.|
|signal_units|Physical units in the same order. Retain NU as recorded and avoid comparing absolute amplitudes across modalities.|
|file_size_bytes|Header plus its one waveform file counted once.|
|missing_values|Count of nonfinite decoded pre-alarm channel values.|
|missing_ratio|Missing values divided by pre_alarm_samples times num_signals, with the full product in the denominator.|
|constant_channels_last_10s|Number of channels with finite, exactly identical values throughout seconds 290 to 300 exclusive. No inference about cause.|
|alarm_type|Exact first header comment checked against ALARMS. Asystole, Bradycardia, Tachycardia, Ventricular_Tachycardia or Ventricular_Flutter_Fib. Bradycardia and Tachycardia denote the challenge's extreme rate categories.|
|label|True alarm maps to 1 and False alarm to 0. The numeric ALARMS column must agree.|
|decode_status|ok after decoding and checks, otherwise invalid.|
|error|Exception and explanation for an invalid record.|

summary.json counts every extracted file including manifests. Its channel counts are channel occurrences, not alarm frequencies. Distributions and missing-value totals use valid rows. File-pair and index checks compare the complete directory. decode_errors.csv lists failed records. A nonfinite fraction cannot detect clipping, artifacts or constant channels.

Exclude labels, IDs, filenames, header comments, full duration, file sizes and retrospective values from the model matrix. IDs encode category and recording length. The [challenge](https://physionet.org/content/challenge-2015/1.0.0/) permits retrospective data only in the separate retrospective task.
