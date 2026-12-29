<!-- Generated from curriculum JSON. Do not edit. -->

# Pipelines

Module: Machine Learning · Topic ID: `machine-learning-033`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Pipelines and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Class imbalance](<machine-learning-032.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local synthetic or permitted public data: If the task does not name data, generate 300 rows locally with seed 42 and a target appropriate to the task. Set aside the holdout before fitting any preprocessing; add missingness, groups or time order only if the task calls for it.

## Practical implementation

- Build a ColumnTransformer pipeline for numeric and categorical features
- Record reproducible results, one failure case and a justified improvement.

## Optional practice exercises

- [Kaggle Learn: Exercise: Pipelines](<https://www.kaggle.com/code/alexisbcook/exercise-pipelines>)

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- How does a pipeline prevent leakage?

## Interview questions

- Explain your design choices and limitations for Pipelines using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

## Official documentation

- [Pipeline: chaining estimators](<https://scikit-learn.org/stable/modules/compose.html#pipeline-chaining-estimators>)

## Primary video

- [Machine Learning Pipelines A-Z | Day 29 | 100 Days of Machine Learning](<https://www.youtube.com/watch?v=xOccYkgRV4Q>) · CampusX · 45:38
  - 21:35 pipeline strategy; 30:00 pipeline creation
  - Scope: YouTube creator metadata verified; playback and exact runtime not tested.

## Optional alternatives

- [How do I encode categorical features using scikit-learn?](<https://www.youtube.com/watch?v=irHhDMbw3xo>) · Data School · Runtime not confirmed
  - 15:01 ColumnTransformer; watch the relevant pipeline example only
  - Scope: ColumnTransformer and Pipeline with safe cross-validation.

Next in this module: [Calibration and threshold selection](<machine-learning-040.md>)

[Source JSON](../../../curriculum/lessons/machine-learning-033.json)
