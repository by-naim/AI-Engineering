<!-- Generated from curriculum JSON. Do not edit. -->

# Feature scaling

Module: Machine Learning · Topic ID: `machine-learning-005`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Feature scaling and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Categorical encoding](<machine-learning-004.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local synthetic or permitted public data: If the task does not name data, generate 300 rows locally with seed 42 and a target appropriate to the task. Set aside the holdout before fitting any preprocessing; add missingness, groups or time order only if the task calls for it.

## Practical implementation

- Compare scaled and unscaled KNN on features with unequal units
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Why do trees usually not need scaling?

## Interview questions

- Explain your design choices and limitations for Feature scaling using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

## Official documentation

- [Standardization](<https://scikit-learn.org/stable/modules/preprocessing.html#standardization-or-mean-removal-and-variance-scaling>)
- [Scaling features to a range](<https://scikit-learn.org/stable/modules/preprocessing.html#scaling-features-to-a-range>)

## Primary video

- [Feature Scaling - Standardization | Day 24 | 100 Days of Machine Learning](<https://www.youtube.com/watch?v=1Yw9sC0PNwY>) · CampusX · 32:37
  - 13:55 code example and outliers
  - Scope: Standardization and the effect of outliers; apply scaling inside the training pipeline.

## Optional alternatives

- [Standardization Vs Normalization- Feature Scaling](<https://www.youtube.com/watch?v=mnKm3YP56PY>) · Krish Naik · Runtime not confirmed
  - Scope: Compare scaling concepts; fit scalers on the training fold only.
- [Standardized Data](<https://www.youtube.com/watch?v=A88rDEf-pfk>) · StatQuest with Josh Starmer · 0:29
  - Scope: Covers standardization; consult lesson reading for min-max and robust scaling.

Next in this module: [Feature engineering and selection](<machine-learning-006.md>)

[Source JSON](../../../curriculum/lessons/machine-learning-005.json)
