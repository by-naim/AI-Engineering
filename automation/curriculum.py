"""Read the ordered curriculum without advancing learner progress."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def load_topics():
    data = json.loads((ROOT / "curriculum" / "roadmap.json").read_text(encoding="utf-8"))
    topics = [topic for module in data["modules"] for topic in module["topics"]]
    ids = [topic["id"] for topic in topics]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate topic IDs")
    return topics

def next_topic(completed_ids):
    return next((topic for topic in load_topics() if topic["id"] not in completed_ids), None)

if __name__ == "__main__":
    print(json.dumps(next_topic(set()), indent=2))
