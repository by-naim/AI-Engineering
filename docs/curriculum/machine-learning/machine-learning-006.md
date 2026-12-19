<!-- Generated from curriculum JSON. Do not edit. -->

# Feature engineering and selection

Module: Machine Learning · Topic ID: `machine-learning-006`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Feature engineering and selection and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Feature scaling](<machine-learning-005.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [StatQuest: Decision Trees, Part 2 - Feature Selection and Missing Data](<https://www.youtube.com/watch?v=wpNl-JwwplA>) · StatQuest with Josh Starmer · 5:16
  - Scope: Feature-selection example is specific to trees; compare general-purpose selectors using the lesson exercise.

## Official documentation

- [Preprocessing data](<https://scikit-learn.org/stable/modules/preprocessing.html>)
- [Feature selection](<https://scikit-learn.org/stable/modules/feature_selection.html>)

## Practice data

- Local synthetic or permitted public data: If the task does not name data, generate 300 rows locally with seed 42 and a target appropriate to the task. Set aside the holdout before fitting any preprocessing; add missingness, groups or time order only if the task calls for it.

## Practical implementation

- Compare feature selection inside cross-validation with a baseline
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- How can feature selection leak information?

## Interview questions

- Explain your design choices and limitations for Feature engineering and selection using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [Linear regression](<machine-learning-008.md>)

[Source JSON](../../../curriculum/lessons/machine-learning-006.json)
