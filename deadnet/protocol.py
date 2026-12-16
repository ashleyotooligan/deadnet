"""Deadnet v1. A tape is an ordered, self-contained record of the network."""
from __future__ import annotations

import hashlib
import json
from itertools import islice
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NETWORK = json.loads((ROOT / "world/network.json").read_text(encoding="utf-8"))
START = "0" * 96
SOURCES = ("score", "local", "ollama")


def canonical(record):
    return json.dumps(record, sort_keys=True, ensure_ascii=True,
                      separators=(",", ":"), allow_nan=False).encode("ascii")


def digest(record):
    return hashlib.sha384(b"deadnet/1\0" + canonical(record)).hexdigest()


def read(path):
    def pairs(xs):
        result = dict(xs)
        if len(result) != len(xs):
            raise ValueError("Duplicate JSON key")
        return result
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=pairs)


def write(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


class Tape:
    """One writer; all cross-room citations must be carried by a previous witness."""

    def __init__(self):
        self.events = []
        self.head = START

    def audience(self, room):
        return NETWORK["rooms"][room][3]

    def inbox(self, agent, *, limit=None):
        """Return the latest visible messages in chronological order."""
        newest_first = (e for e in reversed(self.events) if agent in self.audience(e["room"]))
        messages = list(islice(newest_first, limit))
        messages.reverse()
        return messages

    def add(self, room, agent, parent, title, text, source):
        number = len(self.events) + 1
        if not isinstance(room, str) or room not in NETWORK["rooms"]:
            raise ValueError(f"{number}: unknown room")
        if agent not in self.audience(room) or source not in SOURCES:
            raise ValueError(f"{number}: invalid resident or source")
        if type(parent) is not int or not 0 <= parent < number:
            raise ValueError(f"{number}: impossible parent")
        if parent and agent not in self.audience(self.events[parent - 1]["room"]):
            raise ValueError(f"{number}: cannot cite an unseen message")
        for field, limit in ((title, 48), (text, 240)):
            if (not isinstance(field, str) or field.strip() != field or len(field) > limit
                    or not field.isprintable() or not field.isascii()):
                raise ValueError(f"{number}: invalid text or title")
        if not text:
            raise ValueError(f"{number}: empty message")
        e = dict(id=number, room=room, agent=agent, parent=parent, title=title,
                 text=text, source=source, prev=self.head)
        self.head = e["hash"] = digest(e)
        self.events.append(e)
        return e

    def export(self):
        return dict(version="deadnet/1", network=digest(NETWORK),
                    head=self.head, events=self.events)

    @classmethod
    def load(cls, obj):
        if not isinstance(obj, dict) or not isinstance(obj.get("events"), list):
            raise ValueError("Expected a Deadnet tape")
        tape = cls()
        for row in obj["events"]:
            if not isinstance(row, dict):
                raise ValueError("Expected an event object")
            event = tape.add(*(row.get(k) for k in ("room", "agent", "parent",
                                                     "title", "text", "source")))
            if canonical(event) != canonical(row):
                raise ValueError(f"Event {event['id']} was changed")
        if canonical(obj) != canonical(tape.export()):
            raise ValueError("Tape version, network or head mismatch")
        return tape


def episode():
    tape = Tape()
    for line in (ROOT / "world/two-rings.txt").read_text(encoding="ascii").splitlines():
        if line and not line.startswith("#"):
            room, who, origin, title, text = line.split("|", 4)
            tape.add(room, who, int(origin), "" if title == "-" else title, text, "score")
    return tape
