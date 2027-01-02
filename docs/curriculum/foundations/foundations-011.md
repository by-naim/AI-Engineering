<!-- Generated from curriculum JSON. Do not edit. -->

# Git and GitHub engineering workflow

Module: Foundations · Topic ID: `foundations-011`

[Module index](index.md) · [Curriculum index](../index.md)

This page is a learning guide, not evidence of learner completion.

## Estimated time

- Quick Revision: 35 min
- Standard Learning: 75 min
- Deep Learning Session: 150 min

## Learning objectives

- Use commits, diffs, branches and safe merges to track experiments.
- Separate source, data, credentials and generated artifacts; document a reproducible change.

## Prerequisites

- foundations-002

## Mathematical concepts

No separate math notes listed; follow the lesson resources where applicable.

**Practice first.** Attempt the concept questions and the core implementation without a tutorial. Use official documentation to unblock yourself; watch the primary video only if needed. Optional exercises and conceptual videos are not completion requirements.

## Practice data

- Local practice fixture: Create a disposable local repository with two small Python files, a README and a fake .env.example containing no real keys.

## Practical implementation

- Create a baseline commit, make a focused branch, inspect the diff, resolve a deliberately created merge conflict and merge locally.
- Write a .gitignore excluding environments, .env and generated artifacts. Inspect git status before staging; document a PR-style change summary.

## Acceptance criteria

- Show a git log and diff from the disposable repo, one resolved conflict and evidence that an ignored dummy .env was not tracked.
- Keep the real learning repository's history untouched; save the workflow record and small Python practice file.
- Record commands, environment, actual observed results and at least one failure case; do not claim unrun tests passed.

## Conceptual questions

- What is the difference between the working tree, staging area and commit?
- When would you revert rather than rewrite shared history?

## Interview questions

- Describe a safe way to review and roll back a failed model experiment.

## Independent coding challenges

- Repeat the branch and merge steps from memory in a new disposable repository.

## Official documentation

- [Pro Git: recording changes](<https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository.html>)
- [Pro Git: branching and merging](<https://git-scm.com/book/en/v2/Git-Branching-Basic-Branching-and-Merging>)

## Primary video

- [Git Tutorial for Beginners: Command-Line Fundamentals](<https://www.youtube.com/watch?v=HVsySz-h9r4>) · Corey Schafer · Runtime not confirmed
  - Record changes, examine history and work with branches.
  - Scope: Use command-line basics; practise modern git switch and safe conflict resolution using current docs.

Next in this module: [Linux shell and reproducible Python environments](<foundations-012.md>)

[Source JSON](../../../curriculum/lessons/foundations-011.json)
