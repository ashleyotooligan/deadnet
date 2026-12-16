import unittest

from deadnet.dialect import naming
from deadnet.protocol import ROOT, Tape, read
from tools.compare import compare


class DialectTests(unittest.TestCase):
    def test_paired_runs_start_with_same_distinct_words(self):
        for seed in range(10):
            loop, full = naming(seed)
            split, islands = naming(seed, split=True)
            self.assertEqual(full["initial"], islands["initial"])
            self.assertEqual(len(set(full["initial"].values())), 6)
            self.assertEqual(len(loop.events), full["turns"] * 2)
            self.assertEqual(Tape.load(split.export()).head, split.head)
            available = {a: {w} for a, w in islands["initial"].items()}
            for i in range(0, len(split.events), 2):
                call, answer = split.events[i:i+2]
                source, recipient = call["agent"], answer["agent"]
                self.assertNotEqual(source, recipient)
                self.assertEqual(answer["parent"], call["id"])
                self.assertEqual(call["room"], answer["room"])
                available[recipient] |= available[source]
            for a, words in islands["inventory"].items():
                self.assertTrue(set(words) <= available[a])
            self.assertFalse(islands["one_name"])

    def test_one_meeting_cannot_produce_agreement(self):
        _, result = naming(1, limit=1)
        self.assertFalse(result["component_agreement"])
        self.assertEqual(result["successes"], 0)

    def test_published_trials_are_reproducible(self):
        self.assertEqual(compare(100), read(ROOT / "examples/comparison.json"))
