<!-- Generated from curriculum JSON. Do not edit. -->

# Foundation models

Module: Modern Ai · Topic ID: `modern-ai-003`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Foundation models and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Vision transformer applications and comparison](<modern-ai-002.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [What Are Foundation Models?](<https://www.youtube.com/watch?v=nCtHAlvkABo>) · IBM Technology · 0:46
  - Pretraining and downstream adaptation
  - Scope: 46-second orientation, not a stand-alone lesson. Read the foundation models report introduction before the benchmark.

## Official documentation

- [Stanford CRFM: On the Opportunities and Risks of Foundation Models](<https://arxiv.org/abs/2108.07258>)

## Practice data

- Local synthetic or permitted public data: If the task does not name data, construct a fixed local fixture of 12 representative inputs, with held-out cases and one expected failure. Use simulated services or a small model; no paid call is required.

## Practical implementation

- Compare zero-shot and supervised predictions on a small benchmark
- Record reproducible results, one failure case and a justified improvement.
- Use one fixed, labeled toy dataset and the same held-out split for both baselines. Report the model and metric, and state whether any outputs were simulated.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.
- Compare the zero-shot and supervised baselines on identical held-out examples; disclose any simulation and do not treat simulated scores as model performance.

## Conceptual questions

- What makes a model a foundation model?

## Interview questions

- Explain your design choices and limitations for Foundation models using the experiment as evidence.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [CLIP and contrastive learning](<modern-ai-006.md>)

[Source JSON](../../../curriculum/lessons/modern-ai-003.json)
