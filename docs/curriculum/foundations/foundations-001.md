<!-- Generated from curriculum JSON. Do not edit. -->

# Python fundamentals

Module: Foundations · Topic ID: `foundations-001`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 120 min

## Learning objectives

- Explain Python fundamentals without notes
- Apply Python fundamentals to a small reproducible problem

## Prerequisites

No formal prerequisite listed.

## Mathematical concepts

- Arithmetic mean: divide the sum of valid readings by the count of valid readings. Define what to return if the count is zero.

## Primary video

- [Python Tutorial for Beginners 3: Integers and Floats - Working with Numeric Data](<https://www.youtube.com/watch?v=khKv-8q7YmY>) · Corey Schafer · 11:55
  - Scope: Numeric types, conversions and operators. Use the Python tutorial and exercises for strings and control flow.

## Official documentation

- [Python tutorial: an informal introduction](<https://docs.python.org/3/tutorial/introduction.html>)
- [Python tutorial: control flow](<https://docs.python.org/3/tutorial/controlflow.html>)

## Practice data

- Self-generated synthetic data: Use the small input in the exercise or create 12 deterministic examples. For numeric work use a fixed seed (42); include one empty or boundary input and save inputs with expected values.

## Practical implementation

- Parse a list of raw numeric strings, reject invalid values, calculate mean and count.
- Test empty input, invalid strings and negative numbers.

## Acceptance criteria

- Save a runnable notebook or script with explicit inputs and reproducible steps.
- Include a normal example, one meaningful edge case and the actual observed result. Explain what would make the result unreliable.
- For inputs 7, x, and -3, reject x and report count 2; test empty and all-invalid input without dividing by zero.

## Conceptual questions

- What is dynamic typing?

## Multiple-choice practice

- A parser receives ['7', 'x', '-3']. Invalid numeric strings are skipped. What mean and count should it return? A. Mean 2, count 3 · B. Mean 2, count 2 · C. Mean 5, count 2

## Interview questions

- How do mutable and immutable values differ?

## Independent coding challenges

- Test empty input, invalid strings and negative numbers.

Next in this module: [Python functions and collections](<foundations-002.md>)

[Source JSON](../../../curriculum/lessons/foundations-001.json)
