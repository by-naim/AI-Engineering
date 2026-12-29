<!-- Generated from curriculum JSON. Do not edit. -->

# Train validation test splits and leakage

Module: Machine Learning · Topic ID: `machine-learning-007`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Train validation test splits and leakage and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Exploratory data analysis](<machine-learning-002.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local synthetic or permitted public data: If the task does not name data, generate 300 rows locally with seed 42 and a target appropriate to the task. Set aside the holdout before fitting any preprocessing; add missingness, groups or time order only if the task calls for it.

## Practical implementation

- Compare preprocessing before and after splitting on synthetic data; demonstrate leakage
- Record reproducible results, one failure case and a justified improvement.

## Optional practice exercises

- [Kaggle Learn: Exercise: Model Validation](<https://www.kaggle.com/code/dansbecker/exercise-model-validation>)

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- What is target leakage?
- Why does fitting an imputer before the split leak information even if no target column is present?

## Interview questions

- Explain your design choices and limitations for Train validation test splits and leakage using the experiment as evidence.
- For repeat customers measured weekly, choose whether to split by time, group, or both and explain which evaluation question your choice answers.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

## Official documentation

- [Cross-validation: evaluating estimator performance](<https://scikit-learn.org/stable/modules/cross_validation.html>)
- [Data leakage](<https://scikit-learn.org/stable/common_pitfalls.html#data-leakage>)

## Primary video

- [Train/Dev/Test Sets (C2W1L01)](<https://www.youtube.com/watch?v=1waHlpKiNyY>) · DeepLearningAI · 12:05
  - Scope: Covers split purpose, not every leakage pattern.

## Optional alternatives

- [Machine Learning Tutorial Python - 7: Training and Testing Data](<https://www.youtube.com/watch?v=fwY9Qv96DJY>) · codebasics · Runtime not confirmed
  - Scope: Hands-on train_test_split; the official reading covers validation and leakage separately.

Next in this module: [Missing values and outliers](<machine-learning-003.md>)

[Source JSON](../../../curriculum/lessons/machine-learning-007.json)
