from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, MagicMock

from deadnet.agents import advance, model_reply
from deadnet.protocol import ROOT, Tape, episode, read
from deadnet.view import bundle


class NetworkTests(unittest.TestCase):
    def test_published_tape_is_the_score(self):
        tape = Tape.load(read(ROOT / "examples/two-rings.json"))
        self.assertEqual(episode().export(), tape.export())
        self.assertEqual([x["id"] for x in tape.events if x["title"]], [7, 15, 23, 31, 39, 47])

    def test_unseen_message_is_not_a_valid_parent(self):
        t = Tape()
        t.add("exchange", "pip", 0, "", "Dial?", "local")
        self.assertEqual([], t.inbox("hex"))
        with self.assertRaisesRegex(ValueError, "unseen"):
            t.add("booths", "hex", 1, "", "Saw that", "local")
        t.add("booths", "moss", 1, "", "Dial.", "local")
        self.assertEqual([2], [x["id"] for x in t.inbox("hex")])

    def test_membership_and_time_are_enforced(self):
        for who, parent in [("hex", 0), ("pip", 1), ("pip", -1), ("pip", False)]:
            with self.subTest(who=who, parent=parent), self.assertRaises(ValueError):
                Tape().add("exchange", who, parent, "", "test", "local")

    def test_inbox_limit_counts_only_messages_the_resident_heard(self):
        tape = episode()
        for who in ("pip", "hex", "moss"):
            visible = [e for e in tape.events if who in tape.audience(e["room"])]
            self.assertEqual(tape.inbox(who), visible)
            for limit in (0, 1, 8, 12, len(tape.events)):
                with self.subTest(who=who, limit=limit):
                    expected = visible[-limit:] if limit else []
                    self.assertEqual(tape.inbox(who, limit=limit), expected)

    def test_no_multiline_or_control_payloads(self):
        for text in ("", " ", "line\nbreak", "\033[31m", "X" * 241, "x\x7f", "note \u202e"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                Tape().add("exchange", "pip", 0, "", text, "local")

    def test_crash_and_resume_at_boundary(self):
        full = advance(Tape(), 72, 131)
        for n in (1, 5, 29, 30, 45):
            part = Tape.load(advance(Tape(), n, 131).export())
            self.assertEqual(advance(part, 72 - n, 131).export(), full.export())
        self.assertNotEqual(full.head, advance(Tape(), 72, 132).head)

    def test_detects_partial_edits_and_reordering(self):
        original = episode().export()
        for kind in ("change", "swap", "truncate", "new_network"):
            obj = deepcopy(original)
            if kind == "change":
                obj["events"][3]["text"] = "One ring."
            elif kind == "swap":
                obj["events"].reverse()
            elif kind == "truncate":
                obj["events"].pop()
            else:
                obj["network"] = "0"*96
            with self.subTest(change=kind), self.assertRaises(ValueError):
                Tape.load(obj)

    @patch("deadnet.agents.urllib.request.build_opener")
    def test_model_only_gets_visible_context_and_cannot_change_identity(self, build):
        client = build.return_value
        response = client.open.return_value.__enter__.return_value
        def fake(content):
            response.read.return_value = json.dumps({"message": {"content": json.dumps(content)}}).encode()
        fake({"text": "Test.", "title": ""})
        t = episode()
        advance(t, 1, 3, "mock")
        event = t.events[-1]
        req = client.open.call_args.args[0]
        self.assertEqual(req.full_url, "http://127.0.0.1:11434/api/chat")
        prompt = json.loads(json.loads(req.data)["messages"][1]["content"])
        self.assertLessEqual(len(prompt["inbox"]), 8)
        for e in prompt["inbox"]:
            self.assertIn(event["agent"], t.audience(e["room"]))
            self.assertLess(e["id"], event["id"])
        fake({"agent": "pip", "text": "Forged.", "title": ""})
        with self.assertRaises(ValueError):
            advance(t, 1, 3, "mock")

    def test_model_text_cannot_break_out_of_data_element(self):
        t = Tape()
        attack = "</script><script>alert('example')</script>"
        t.add("exchange", "pip", 0, "", attack, "ollama")
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "check.html"
            bundle(t, target)
            html = target.read_text(encoding="utf-8")
            self.assertNotIn(attack, html)
            self.assertIn(r"\u003c/script\u003e", html)

    def test_committed_viewer_is_current(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "check.html"
            bundle(episode(), target)
            self.assertEqual(target.read_bytes(), (ROOT / "Deadnet.html").read_bytes())

    def test_scene_dimensions_and_ascii(self):
        for p in (ROOT / "art").rglob("*.txt"):
            lines = p.read_text(encoding="ascii").splitlines()
            self.assertTrue(all(line.isprintable() for line in lines), p)
            if p.parent.name == "rooms":
                self.assertEqual([len(s) for s in lines], [101] * 37, p)
