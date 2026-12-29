<!-- Generated from curriculum JSON. Do not edit. -->

# Calibration and threshold selection

Module: Machine Learning · Topic ID: `machine-learning-040`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Calibration and threshold selection and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Pipelines](<machine-learning-033.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local synthetic or permitted public data: If the task does not name data, generate 300 rows locally with seed 42 and a target appropriate to the task. Set aside the holdout before fitting any preprocessing; add missingness, groups or time order only if the task calls for it.

## Practical implementation

- Plot reliability curves and tune a threshold on validation data
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- How does calibration differ from discrimination?

## Interview questions

- Explain your design choices and limitations for Calibration and threshold selection using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

## Official documentation

- [Probability calibration](<https://scikit-learn.org/stable/modules/calibration.html>)
- [Tuning the decision threshold](<https://scikit-learn.org/stable/modules/classification_threshold.html>)

## Primary video

- [Probability Calibration for Classification (Platt, isotonic, logistic and beta)](<https://www.youtube.com/watch?v=O5undKIazqs>) · CanConTech · 21:22
  - Scope: Classifier probability calibration methods; tune threshold separately on validation data.

## Optional alternatives

- [Machine Learning Crash Course: Classification](<https://www.youtube.com/watch?v=QM0sYbEQSkM>) · Google for Developers · Runtime not confirmed
  - Scope: Classification threshold intuition; use the official reading to tune thresholds on validation data only.
- [ROC and AUC, Clearly Explained!](<https://www.youtube.com/watch?v=4jRBRDbJemM>) · StatQuest with Josh Starmer · 16:17
  - Scope: Explains thresholds and ROC tradeoffs, not probability calibration; use the reading for calibration.

Next in this module: [Generalization and error analysis](<machine-learning-034.md>)

[Source JSON](../../../curriculum/lessons/machine-learning-040.json)
