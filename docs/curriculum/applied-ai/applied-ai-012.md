<!-- Generated from curriculum JSON. Do not edit. -->

# CI/CD and safe releases for AI services

Module: Applied Ai · Topic ID: `applied-ai-012`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Explain continuous integration versus delivery and deployment.
- Create a minimal CI pipeline for tests, artifact validation and an approval-controlled release.

## Prerequisites

- foundations-011
- foundations-015
- applied-ai-011

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local practice fixture: Use a disposable local sample or learner-owned test branch with a tiny predictor, test suite and versioned artifact. Do not deploy to the live Telegram bot.

## Practical implementation

- Prepare a GitHub Actions pull-request test workflow with read-only permissions, pinned/maintained action versions and explicit dependency setup.
- Demonstrate a failing and passing check in an authorized test repository/branch or document local equivalents and any unavailable remote CI. Write a release checklist requiring approval and a rollback command.

## Acceptance criteria

- Save workflow YAML, a runnable local test script, actual logs clearly marked local or CI, and a release/rollback checklist.
- Never expose secrets to untrusted PRs, auto-deploy to production or publish packages during practice.
- Record commands, environment, actual observed results and at least one failure case; do not claim unrun tests passed.

## Conceptual questions

- Why gate release on reproducible tests rather than a successful build alone?
- What makes a rollback reliable?

## Interview questions

- Design a CI/CD pipeline for a model and API with separate tests and manual promotion.

## Independent coding challenges

- Simulate a failing regression, verify the release gate blocks it, and document recovery.

## Official documentation

- [GitHub Actions: building and testing Python](<https://docs.github.com/en/actions/tutorials/build-and-test-code/python?learn=continuous_integration&learnProduct=actions>)
- [pytest getting started](<https://docs.pytest.org/en/stable/getting-started.html>)

## Primary video

- [Automated Testing in Python with pytest, tox, and GitHub Actions](<https://www.youtube.com/watch?v=DhUpxWjOhME>) · mCoding · Runtime not confirmed
  - 21:18 test on commit with GitHub Actions; use the modern Python workflow guide.
  - Scope: Focus on the test workflow; current action versions and permissions must come from GitHub documentation, not the older video.

Next in this module: [Production LLM observability and cost-aware evaluation](<applied-ai-013.md>)

[Source JSON](../../../curriculum/lessons/applied-ai-012.json)
