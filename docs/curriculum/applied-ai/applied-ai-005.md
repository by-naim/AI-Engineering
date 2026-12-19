<!-- Generated from curriculum JSON. Do not edit. -->

# Data drift and monitoring

Module: Applied Ai · Topic ID: `applied-ai-005`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Data drift and monitoring and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Inference interfaces and batching](<applied-ai-004.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [2.6. Data and prediction drift in ML.](<https://www.youtube.com/watch?v=bMYcB_5gP4I>) · Evidently AI · 16:34
  - 00:15–04:10: prediction versus feature drift; 06:30–13:50: detection methods.
  - Scope: Explains drift signals; add a monitoring response playbook in the exercise.

## Official documentation

- [Evidently: data drift metrics](<https://docs.evidentlyai.com/metrics/explainer_drift>)

## Practice data

- Local synthetic or permitted public data: If not otherwise specified, create 12 synthetic requests or evaluation rows with expected outputs and one invalid input; use a local stub and fixed seed rather than a paid service.

## Practical implementation

- Simulate feature drift and compare distribution and performance metrics
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- Why does drift not always imply performance loss?

## Interview questions

- Explain your design choices and limitations for Data drift and monitoring using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [Privacy and responsible AI in practice](<applied-ai-006.md>)

[Source JSON](../../../curriculum/lessons/applied-ai-005.json)
