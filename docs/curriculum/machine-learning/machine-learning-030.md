<!-- Generated from curriculum JSON. Do not edit. -->

# Cross-validation

Module: Machine Learning · Topic ID: `machine-learning-030`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Cross-validation and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Anomaly detection](<machine-learning-029.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [Machine Learning Fundamentals: Cross Validation](<https://www.youtube.com/watch?v=fSytzGwwBVw>) · StatQuest with Josh Starmer · 6:04
  - Start with the illustration of k-fold splits and model comparison; apply it to a fit-on-training-only Pipeline.
  - Scope: Creator-index verification; playback not tested.

## Official documentation

- [Cross-validation: evaluating estimator performance](<https://scikit-learn.org/stable/modules/cross_validation.html>)

## Practice data

- Local synthetic or permitted public data: If the task does not name data, generate 300 rows locally with seed 42 and a target appropriate to the task. Set aside the holdout before fitting any preprocessing; add missingness, groups or time order only if the task calls for it.

## Practical implementation

- Compare stratified and grouped cross-validation on repeated subjects
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- When is GroupKFold necessary?

## Interview questions

- Explain your design choices and limitations for Cross-validation using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [Time-series validation fundamentals](<machine-learning-039.md>)

[Source JSON](../../../curriculum/lessons/machine-learning-030.json)
