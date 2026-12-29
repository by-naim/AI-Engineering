<!-- Generated from curriculum JSON. Do not edit. -->

# LightGBM and CatBoost

Module: Machine Learning · Topic ID: `machine-learning-023`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain LightGBM and CatBoost and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [XGBoost](<machine-learning-022.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local synthetic or permitted public data: If the task does not name data, generate 300 rows locally with seed 42 and a target appropriate to the task. Set aside the holdout before fitting any preprocessing; add missingness, groups or time order only if the task calls for it.

## Practical implementation

- Benchmark LightGBM and CatBoost on mixed categorical data
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- How do categorical handling strategies differ?

## Interview questions

- Explain your design choices and limitations for LightGBM and CatBoost using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

## Official documentation

- [LightGBM features](<https://lightgbm.readthedocs.io/en/latest/Features.html>)
- [How training is performed in CatBoost](<https://catboost.ai/docs/en/concepts/algorithm-main-stages>)

## Primary video

- [Introduction to XGBOOST | Machine Learning | CampusX](<https://www.youtube.com/watch?v=C6aDw4y8qJ0>) · CampusX · 79:36
  - 01:17:13 LightGBM; 01:18:30 CatBoost (until the end)
  - Scope: Only the final LightGBM and CatBoost chapters are relevant. Use the official library docs for implementation, not the full XGBoost lecture.

## Optional alternatives

- [Master LightGBM in Python: Microsoft’s High-Speed ML Framework (Step-by-Step Tutorial)](<https://www.youtube.com/watch?v=r500yquxBqw>) · Onur Baltaci · Runtime not confirmed
  - Scope: LightGBM implementation, evaluation and tuning; use existing CatBoost reference for comparison.
- [CatBoost Part 2: Building and Using Trees](<https://www.youtube.com/watch?v=3Bg2XRFOTzg>) · StatQuest with Josh Starmer · 16:16
  - Scope: Covers CatBoost, not LightGBM; use the lesson reading to compare LightGBM.

Next in this module: [Stacking](<machine-learning-024.md>)

[Source JSON](../../../curriculum/lessons/machine-learning-023.json)
