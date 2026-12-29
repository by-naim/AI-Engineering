<!-- Generated from curriculum JSON. Do not edit. -->

# Classification project

Module: Machine Learning · Topic ID: `machine-learning-037`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Classification project and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Regression project](<machine-learning-036.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local synthetic or permitted public data: If the task does not name data, generate 300 rows locally with seed 42 and a target appropriate to the task. Set aside the holdout before fitting any preprocessing; add missingness, groups or time order only if the task calls for it.

## Practical implementation

- Build a breast cancer classification benchmark with leakage-safe validation
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- How would you choose a decision threshold?

## Interview questions

- Explain your design choices and limitations for Classification project using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

## Official documentation

- [Column Transformer with Mixed Types (Titanic classification)](<https://scikit-learn.org/stable/auto_examples/compose/plot_column_transformer_mixed_types.html>)

## Primary video

- [End to End Toy Project | Day 13 | 100 Days of Machine Learning](<https://www.youtube.com/watch?v=dr7z7a_8lQw>) · CampusX · 30:43
  - 08:17–16:07 preprocessing/EDA; 16:07 train-test split; 22:10–25:50 model evaluation
  - Scope: Compact end-to-end classification example; skip deployment and implement the independent breast cancer benchmark.

## Optional alternatives

- [Machine Learning Tutorial Python - 8:  Logistic Regression (Binary Classification)](<https://www.youtube.com/watch?v=zM4VZR0px8E>) · codebasics · Runtime not confirmed
  - Scope: Small binary classification example; extend it to the lesson's complete project, including preprocessing and evaluation.

Next in this module: [ML interview review](<machine-learning-038.md>)

[Source JSON](../../../curriculum/lessons/machine-learning-037.json)
