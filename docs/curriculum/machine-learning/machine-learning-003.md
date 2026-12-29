<!-- Generated from curriculum JSON. Do not edit. -->

# Missing values and outliers

Module: Machine Learning · Topic ID: `machine-learning-003`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Missing values and outliers and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Train validation test splits and leakage](<machine-learning-007.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local synthetic or permitted public data: If the task does not name data, generate 300 rows locally with seed 42 and a target appropriate to the task. Set aside the holdout before fitting any preprocessing; add missingness, groups or time order only if the task calls for it.

## Practical implementation

- Inject missing values and outliers; compare median imputation and robust preprocessing
- Record reproducible results, one failure case and a justified improvement.

## Optional practice exercises

- [Kaggle Learn: Exercise: Missing Values](<https://www.kaggle.com/code/alexisbcook/exercise-missing-values>)

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- When is median imputation unsuitable?

## Interview questions

- Explain your design choices and limitations for Missing values and outliers using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

## Official documentation

- [Imputation of missing values](<https://scikit-learn.org/stable/modules/impute.html>)
- [Novelty and outlier detection](<https://scikit-learn.org/stable/modules/outlier_detection.html>)

## Primary video

- [Handling missing data | Numerical Data | Simple Imputer](<https://www.youtube.com/watch?v=mCL2xLBDw8M>) · CampusX · 31:21
  - 03:33 mean/median imputation; 17:15 scikit-learn imputation
  - Scope: Outlier handling is not covered.

## Optional alternatives

- [Handling Missing Data Easily Explained| Machine Learning](<https://www.youtube.com/watch?v=P_iMSYQnqac>) · Krish Naik · Runtime not confirmed
  - Scope: Missing-data intuition and Python imputation; fit preprocessing on training data only.

Next in this module: [Categorical encoding](<machine-learning-004.md>)

[Source JSON](../../../curriculum/lessons/machine-learning-003.json)
