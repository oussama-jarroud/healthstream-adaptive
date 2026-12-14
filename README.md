# HealthStream-Adaptive

## Overview

HealthStream-Adaptive is a Big Data and Machine Learning research project focused on large-scale physiological data processing and real-time ICU alarm classification.

## Research Problem

Processing continuous physiological signals from many patients requires significant computational resources. Complex machine learning models may introduce processing delays under high workloads.

## Proposed Contribution

We propose an adaptive inference mechanism that selects machine learning processing strategies based on:

- Physiological signal quality.
- Model prediction confidence.
- System workload.
- Latency and predictive reliability constraints.

Our objective is to increase sustainable processing capacity while maintaining reliable alarm classification.

## Technologies

- Hadoop HDFS
- Hadoop MapReduce
- YARN
- Apache Spark
- Apache Kafka
- Spark Structured Streaming
- Machine Learning and Deep Learning
- Docker
- Python

## Datasets

- PhysioNet Challenge 2015
- MIMIC-III Waveform Database

## Project Roadmap

- [ ] Dataset exploration
- [ ] Data quality assessment
- [ ] Hadoop distributed storage
- [ ] Spark batch processing
- [ ] Machine learning benchmarking
- [ ] Real-time streaming
- [ ] Adaptive inference controller
- [ ] Performance and scalability evaluation

## Project Status

Under development.

This project is an experimental research prototype and is not intended for clinical decision-making. Scientific novelty and performance improvements remain to be established through further research and experiments.
