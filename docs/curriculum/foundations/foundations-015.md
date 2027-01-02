<!-- Generated from curriculum JSON. Do not edit. -->

# Automated Python and API testing

Module: Foundations · Topic ID: `foundations-015`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Distinguish unit, integration and regression tests.
- Use pytest fixtures, parametrization and FastAPI TestClient for deterministic checks.

## Prerequisites

- foundations-002
- foundations-014

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local practice fixture: Reuse the local predictor, with 8 fixed inputs and expected outputs; include invalid payload and simulated downstream failure.

## Practical implementation

- Write parametrized tests for the prediction logic, tests for /health and /predict, and one failure-mode test.
- Intentionally break the predictor in a temporary copy, observe a failing test, revert the break and rerun.

## Acceptance criteria

- Save tests and actual test output showing failure then recovery; preserve deterministic expected values.
- Mock network calls instead of depending on external APIs.
- Record commands, environment, actual observed results and at least one failure case; do not claim unrun tests passed.

## Conceptual questions

- What distinguishes a unit test from an integration test?
- When can a passing test suite give false confidence?

## Interview questions

- Explain how you choose test cases for a model endpoint with edge inputs.

## Independent coding challenges

- Add a fixture and an independent negative test that catches a real regression.

## Official documentation

- [pytest getting started](<https://docs.pytest.org/en/stable/getting-started.html>)
- [FastAPI TestClient reference](<https://fastapi.tiangolo.com/reference/testclient/>)

## Primary video

- [Pytest Tutorial - How to Test Python Code](<https://www.youtube.com/watch?v=cHYq1MRoyI0>) · freeCodeCamp.org · Runtime not confirmed
  - Basic tests and fixtures (29:49).
  - Scope: Concentrate on assertions, parametrization and fixtures; do not copy AI-generated tests without checking expectations.

[Source JSON](../../../curriculum/lessons/foundations-015.json)
