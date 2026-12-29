<!-- Generated from curriculum JSON. Do not edit. -->

# Class imbalance

Module: Machine Learning · Topic ID: `machine-learning-032`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Class imbalance and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Hyperparameter tuning](<machine-learning-031.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local synthetic or permitted public data: If the task does not name data, generate 300 rows locally with seed 42 and a target appropriate to the task. Set aside the holdout before fitting any preprocessing; add missingness, groups or time order only if the task calls for it.

## Practical implementation

- Compare class weighting and threshold adjustment on imbalanced data
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Why can accuracy hide minority errors?

## Interview questions

- Explain your design choices and limitations for Class imbalance using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

## Official documentation

- [Imbalanced-learn: common pitfalls and recommended practices](<https://imbalanced-learn.org/stable/common_pitfalls.html>)

## Primary video

- [Tutorial 45-Handling imbalanced Dataset  using python- Part 1](<https://www.youtube.com/watch?v=YMPMZmlH5Bo>) · Krish Naik · 13:00
  - Scope: YouTube creator metadata verified; playback and exact runtime not tested.

## Optional alternatives

- [Handling imbalanced dataset in machine learning | Deep Learning Tutorial 21 (Tensorflow2.0 & Python)](<https://www.youtube.com/watch?v=JnlM4yLFNuo>) · codebasics · Runtime not confirmed
  - Scope: Sampling techniques and imbalance intuition; use imbalanced-learn pipelines and train-only resampling for the ML exercise.

Next in this module: [Pipelines](<machine-learning-033.md>)

[Source JSON](../../../curriculum/lessons/machine-learning-032.json)
