<!-- Generated from curriculum JSON. Do not edit. -->

# Classification metrics

Module: Machine Learning · Topic ID: `machine-learning-013`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Classification metrics and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Logistic regression](<machine-learning-012.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local synthetic or permitted public data: If the task does not name data, generate 300 rows locally with seed 42 and a target appropriate to the task. Set aside the holdout before fitting any preprocessing; add missingness, groups or time order only if the task calls for it.

## Practical implementation

- Compute confusion matrix, F1, ROC-AUC and PR-AUC on imbalanced labels
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- When is PR-AUC more informative?

## Interview questions

- Explain your design choices and limitations for Classification metrics using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

## Official documentation

- [Classification metrics](<https://scikit-learn.org/stable/modules/model_evaluation.html#classification-metrics>)

## Primary video

- [Classification Metrics in Machine Learning](<https://www.youtube.com/watch?v=eK-mHaZOV08>) · CampusX · 14:30
  - Scope: Classification metric foundations; calculate F1, ROC-AUC and PR-AUC independently.

## Optional alternatives

- [Precision, Recall and F1-Score](<https://www.youtube.com/watch?v=sJR-1yz7mnI>) · Krish Naik · Runtime not confirmed
  - Scope: Interpret precision, recall and F1; calculate them on your own confusion matrix.
- [Machine Learning Fundamentals: The Confusion Matrix](<https://www.youtube.com/watch?v=Kdsp6soqA7o>) · StatQuest with Josh Starmer · 7:12
  - Scope: Start with confusion-matrix counts; other classification metrics are covered in the lesson reading.

Next in this module: [K-nearest neighbors](<machine-learning-014.md>)

[Source JSON](../../../curriculum/lessons/machine-learning-013.json)
