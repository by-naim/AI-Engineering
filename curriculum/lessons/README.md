# Learning packages

[Browse all modules in the resource index](../../RESOURCE_INDEX.md). Each of the 175 lesson files follows the roadmap's existing topic order and separates optional study resources from independent work.

- **Quick revision:** Skip the video if you can already explain the idea and solve the exercise without help.
- **Standard learning:** Use the primary video or its listed segment, read the official reference, then implement and assess.
- **Deep learning:** Explore one failure case or design trade-off; optional alternatives are for clarification, not extra assignments.

Video metadata (title, channel and duration where exposed) comes from the publisher or public player metadata. Playback was not tested; a missing runtime stays null. Section instructions select the relevant part of a longer lecture; clock times are used only where sourced. A video can be partial if the lesson clearly directs the learner to readings and practice for the remaining material. Local data recipes avoid requiring external datasets; where a task itself names a dataset, record provenance and obey its access and reuse terms.

A lesson's `ready` flag means its resource package was checked, not that a learner completed it. The roadmap's personal progress and Telegram, Calendar and publishing workflows are not changed by resource edits.

After editing lessons, regenerate the index and run the offline tests:

```bash
python scripts/resource_index.py
python -m unittest discover -s tests -v
```

Keep learning. Keep practicing. Study hard.
