<!-- Generated from curriculum JSON. Do not edit. -->

# Debugging and error analysis interviews

Module: Career · Topic ID: `career-005`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain Debugging and error analysis interviews and its limitations
- Complete and evaluate the practical task independently

## Prerequisites

No formal prerequisite listed. Suggested warm-up: [LLM and RAG portfolio project](<career-004.md>).

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

## Primary video

- [Lecture 12 - Debugging ML Models and Error Analysis | Stanford CS229: Machine Learning (Autumn 2018)](<https://www.youtube.com/watch?v=ORrStCArmP4>) · Stanford Online · 78:54
  - The error analysis and debugging walkthrough
  - Scope: Lecture, not an interview mock; give a short verbal explanation after doing the analysis.

## Official documentation

- [Google Machine Learning Crash Course: Classification thresholds and confusion matrix](<https://developers.google.com/machine-learning/crash-course/classification/thresholding>)

## Practice data

- Local synthetic or permitted public data: Use the stated project or exercise. If inputs are not specified, prepare a small local example with an expected result and one edge case so the explanation is reproducible.

## Practical implementation

- Debug a deliberately leaking pipeline and document root cause
- Record reproducible results, one failure case and a justified improvement.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.

## Conceptual questions

- How do you distinguish leakage from overfitting?
- A random split scores 0.92 but a group-held-out split scores 0.61. Give two checks that distinguish leakage from overfitting.

## Interview questions

- Explain your design choices and limitations for Debugging and error analysis interviews using the experiment as evidence.
- Which check would you run first, and what result would change your diagnosis?

## Independent coding challenges

- Repeat the core implementation without copying a tutorial; add a relevant edge-case test.

Next in this module: [Model selection interviews](<career-006.md>)

[Source JSON](../../../curriculum/lessons/career-005.json)
