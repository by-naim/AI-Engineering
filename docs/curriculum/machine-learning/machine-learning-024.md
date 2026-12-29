<!-- Generated from curriculum JSON. Do not edit. -->

# Stacking

Module: Machine Learning · Topic ID: `machine-learning-024`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Stacking and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [LightGBM and CatBoost](<machine-learning-023.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local synthetic or permitted public data: If the task does not name data, generate 300 rows locally with seed 42 and a target appropriate to the task. Set aside the holdout before fitting any preprocessing; add missingness, groups or time order only if the task calls for it.

## Practical implementation

- Build a stacking classifier with out-of-fold predictions
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Why must meta-model training avoid in-sample predictions?

## Interview questions

- Explain your design choices and limitations for Stacking using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

## Official documentation

- [Stacked generalization](<https://scikit-learn.org/stable/modules/ensemble.html#stacked-generalization>)

## Primary video

- [Stacking and Blending Ensembles](<https://www.youtube.com/watch?v=O-aDHBGMqXA>) · CampusX · 35:20
  - Stacking and blending comparison
  - Scope: YouTube creator metadata verified; playback and exact runtime not tested.

## Optional alternatives

- [7.7 Stacking (L07: Ensemble Methods)](<https://www.youtube.com/watch?v=8T2emza6g80>) · Sebastian Raschka · Runtime not confirmed
  - Scope: Stacked generalization with sklearn; train the meta-model using out-of-fold predictions.

Next in this module: [K-means](<machine-learning-025.md>)

[Source JSON](../../../curriculum/lessons/machine-learning-024.json)
