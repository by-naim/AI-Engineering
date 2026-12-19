<!-- Generated from curriculum JSON. Do not edit. -->

# Model selection interviews

Module: Career · Topic ID: `career-006`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Model selection interviews and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [Debugging and error analysis interviews](<career-005.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [ML System Design Interviews: Production ML, Features, A/B Testing & MLOps | Valerii Babushkin](<https://www.youtube.com/watch?v=0RsmRjar66E>) · DataTalksClub ⬛ · Runtime not confirmed
  - 24:28–29:09: metrics, baselines and A/B testing; 44:11–46:02: model selection and validation.
  - Scope: Workshop conversation, not a benchmark; practice defending a baseline, split, metric and deployment trade-off under the same constraints.

## Official documentation

- [scikit-learn model evaluation and scoring](<https://scikit-learn.org/stable/modules/model_evaluation.html>)

## Practice data

- Local synthetic or permitted public data: Use the stated project or exercise. If inputs are not specified, prepare a small local example with an expected result and one edge case so the explanation is reproducible.

## Practical implementation

- Compare candidate models under a fixed compute budget
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- When is a simpler model preferable?
- What evidence would make you replace a simple model with a more complex challenger?

## Interview questions

- Explain your design choices and limitations for Model selection interviews using the experiment as evidence.
- Under a latency budget and a rare positive class, justify a baseline, leakage-safe split, primary metric and promotion threshold.

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [Technical interview mock assessment](<career-007.md>)

[Source JSON](../../../curriculum/lessons/career-006.json)
