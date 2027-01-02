<!-- Generated from curriculum JSON. Do not edit. -->

# Linux shell and reproducible Python environments

Module: Foundations · Topic ID: `foundations-012`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Use shell navigation, paths, process exit codes and environment variables safely.
- Create and recreate a project-local virtual environment with recorded dependencies.

## Prerequisites

- foundations-002

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local practice fixture: Use a temporary local directory with a Python script and a dummy configuration variable. Do not use real credentials.

## Practical implementation

- Navigate with pwd, ls and cd; run a Python script and inspect its exit code.
- Build a .venv, install a small dependency, record its version, recreate the environment and run the same script. Handle a missing environment variable without printing secrets.

## Acceptance criteria

- Record Python and dependency versions plus both runs; show success and a controlled missing-config failure.
- Keep .venv, .env and caches out of Git.
- Record commands, environment, actual observed results and at least one failure case; do not claim unrun tests passed.

## Conceptual questions

- Why avoid installing project packages into the system Python?
- How do environment variables and exit codes help automation?

## Interview questions

- Explain how to make a teammate's Linux setup reproducible.

## Independent coding challenges

- Recreate your script in a fresh environment and test missing config.

## Official documentation

- [Python virtual environments and packages](<https://docs.python.org/3/tutorial/venv.html>)
- [Ubuntu: Linux command line for beginners](<https://ubuntu.com/tutorials/command-line-for-beginners>)

## Primary video

- [Python Tutorial: VENV (Mac & Linux) - How to Use Virtual Environments with the Built-In venv Module](<https://www.youtube.com/watch?v=Kg1Yvry_Ydk>) · Corey Schafer · Runtime not confirmed
  - Creating, activating and recreating virtual environments.
  - Scope: The video focuses on Python isolation; use the Linux reading for shell commands and current Python docs for package setup.

Next in this module: [HTTP REST and JSON API clients](<foundations-013.md>)

[Source JSON](../../../curriculum/lessons/foundations-012.json)
