<!-- Generated from curriculum JSON. Do not edit. -->

# SHAP and LIME

Module: Machine Learning · Topic ID: `machine-learning-035`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain SHAP and LIME and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Dataset shift and robustness](<machine-learning-041.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local synthetic or permitted public data: If the task does not name data, generate 300 rows locally with seed 42 and a target appropriate to the task. Set aside the holdout before fitting any preprocessing; add missingness, groups or time order only if the task calls for it.

## Practical implementation

- Explain tree predictions using SHAP and compare local explanations with LIME
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Why are feature attributions not causal effects?

## Interview questions

- Explain your design choices and limitations for SHAP and LIME using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

## Official documentation

- [SHAP documentation](<https://shap.readthedocs.io/en/latest/>)
- [LIME: official implementation and examples](<https://github.com/marcotcr/lime>)

## Primary video

- [Explainable AI explained! | #4 SHAP](<https://www.youtube.com/watch?v=9haIOplEIGM>) · DeepFindr · 15:50
  - 03:50 Shapley values; 09:34 code examples; 14:30 visualization
  - Scope: SHAP focus; use the lesson reading for LIME.

## Optional alternatives

- [An introduction to LIME for local interpretations | Intuition and Algorithm |](<https://www.youtube.com/watch?v=dQ_jvRkzN1Q>) · A Data Odyssey · Runtime not confirmed
  - 01:48 example; 02:32 algorithm; 04:07 algorithm choices
  - Scope: LIME algorithm choices and local surrogate limitations; compare with the existing SHAP lesson.

Next in this module: [Regression project](<machine-learning-036.md>)

[Source JSON](../../../curriculum/lessons/machine-learning-035.json)
