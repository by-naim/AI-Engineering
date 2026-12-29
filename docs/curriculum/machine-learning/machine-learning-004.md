<!-- Generated from curriculum JSON. Do not edit. -->

# Categorical encoding

Module: Machine Learning · Topic ID: `machine-learning-004`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Categorical encoding and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Missing values and outliers](<machine-learning-003.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local synthetic or permitted public data: If the task does not name data, generate 300 rows locally with seed 42 and a target appropriate to the task. Set aside the holdout before fitting any preprocessing; add missingness, groups or time order only if the task calls for it.

## Practical implementation

- Compare one-hot and ordinal encoding on synthetic categories including unseen values
- Record reproducible results, one failure case and a justified improvement.

## Optional practice exercises

- [Kaggle Learn: Exercise: Categorical Variables](<https://www.kaggle.com/code/alexisbcook/exercise-categorical-variables>)

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- When does ordinal encoding introduce false order?

## Interview questions

- Explain your design choices and limitations for Categorical encoding using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

## Official documentation

- [Encoding categorical features](<https://scikit-learn.org/stable/modules/preprocessing.html#encoding-categorical-features>)

## Primary video

- [One Hot Encoding | Handling Categorical Data | Day 27 | 100 Days of Machine Learning](<https://www.youtube.com/watch?v=U5oCv3JKWKA>) · CampusX · 30:12
  - 18:30 sklearn code example
  - Scope: One-hot encoding and the sklearn example; compare ordinal encoding in the local task.

## Optional alternatives

- [Feature Engineering-How to Perform One Hot Encoding for Multi Categorical Variables](<https://www.youtube.com/watch?v=6WDFfaYtN6s>) · Krish Naik · Runtime not confirmed
  - Scope: One-hot encoding of multiple categorical features; use train-fitted sklearn encoders in your exercise.
- [One-Hot, Label, Target and K-Fold Target Encoding, Clearly Explained!!!](<https://www.youtube.com/watch?v=589nCGeWG1w>) · StatQuest with Josh Starmer · 15:23
  - Scope: Creator-index verification; playback not tested.

Next in this module: [Feature scaling](<machine-learning-005.md>)

[Source JSON](../../../curriculum/lessons/machine-learning-004.json)
