<!-- Generated from curriculum JSON. Do not edit. -->

# Random forests

Module: Machine Learning · Topic ID: `machine-learning-019`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Random forests and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Bagging and voting](<machine-learning-018.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [StatQuest: Random Forests Part 1 - Building, Using and Evaluating](<https://www.youtube.com/watch?v=J4Wdy0Wc_xQ>) · StatQuest with Josh Starmer · 9:54
  - Scope: Creator-index verification; playback not tested.

## Official documentation

- [Random forests](<https://scikit-learn.org/stable/modules/ensemble.html#random-forests>)

## Practice data

- Local synthetic or permitted public data: If the task does not name data, generate 300 rows locally with seed 42 and a target appropriate to the task. Set aside the holdout before fitting any preprocessing; add missingness, groups or time order only if the task calls for it.

## Practical implementation

- Train random forests with different feature sampling settings
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Why does feature subsampling reduce correlation?
- How does feature subsampling affect correlation between trees and the variance of the ensemble?

## Interview questions

- Explain your design choices and limitations for Random forests using the experiment as evidence.
- A forest performs well on training but poorly on new sites. Which split and two diagnostics would you use before growing more trees?

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [AdaBoost](<machine-learning-020.md>)

[Source JSON](../../../curriculum/lessons/machine-learning-019.json)
