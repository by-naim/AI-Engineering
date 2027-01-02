# AI Engineering

A self-directed learning portfolio by Md Naim Babu, focused on machine learning, deep learning and computer vision. Learn, implement, validate and share.

## Learning workspace

- [Foundations](01-foundations/): Python and visualization practice.
- [Machine learning](02-machine-learning/): hands-on algorithm notebooks and experiments.
- [Datasets](datasets/): existing shared practice data.
- [Learning resources](RESOURCE_INDEX.md): direct topic videos, official readings and practice for all 186 lessons.
- [Curriculum](curriculum/): learning sequence.
- [Lesson pages](docs/curriculum/index.md): generated Markdown for the full curriculum.
- [Personal assistant setup](automation/README.md): local preview, Telegram commands, private progress, revisions, and optional Calendar adapter.

The resource index covers all ten modules, including deep learning, computer vision and modern AI. The [2027 engineering skill map](docs/engineering-roadmap-2027.md) adds a practical application-engineering path without replacing the ML/DL/CV specialization. Practice notebooks are separate from the lesson plans.

## Getting started

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook
```

Run notebooks from their own topic folders when using adjacent datasets. Existing notebooks are preserved; some historical paths may require adjustment.

## Daily practice

Start with the coding task and use documentation to unblock yourself. Videos and supplemental Kaggle exercises are optional; skip a video when you can explain and implement the concept. See the [practice-first learning workflow](docs/learning-philosophy.md#practice-first-workflow). Save your own notebooks, Python implementations and task solutions in the corresponding topic directory. Lesson packages live in `curriculum/lessons/`, not in personal practice files. Only mark topics completed after actual practice and assessment.

## Learning activity

[![365-day learning contribution heatmap, Asia/Dhaka](https://by-naim.github.io/AI-Engineering/heatmap.svg)](https://by-naim.github.io/AI-Engineering/)

[Open the learning dashboard](https://by-naim.github.io/AI-Engineering/) · [What is counted and shared](dashboard/README.md)

Only explicitly approved aggregates are published. The Telegram `/heatmap` command shows private study activity and module progress separately. Neither view sets a daily target or applies a streak penalty.

## Status

The personal assistant is implemented for a local runtime and validated with mocked services. The optional personal learning coach provides scheduled check-ins, read-only GitHub practice evidence, and topic checklists. Live hosting requires the existing worker to run the updated code; Google Calendar writes still require separate opt-in. The activity site is deployed by GitHub Pages when enabled. No repository-wide license has been selected; third-party datasets retain their original terms.
