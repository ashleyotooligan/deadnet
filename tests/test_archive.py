import base64
import unittest

from deadnet.protocol import ROOT, Tape, episode, read

try:
    from deadnet.seal import kem_test, verify, seal
except ImportError:
    verify = None


@unittest.skipIf(verify is None, "Install requirements.txt for the crypto tests")
class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tape = episode()
        self.proof = read(ROOT / "examples/signatures.json")
        self.pin = (ROOT / "examples/registry.sha384").read_text().strip()

    def test_published_signatures(self):
        self.assertEqual(verify(self.tape, self.proof, self.pin), 54)

    def test_changed_signature_fails(self):
        sig = bytearray(base64.b64decode(self.proof["signatures"][17]))
        sig[30] ^= 1
        self.proof["signatures"][17] = base64.b64encode(sig).decode()
        with self.assertRaisesRegex(ValueError, "18"):
            verify(self.tape, self.proof, self.pin)

    def test_suffix_deletion_even_with_valid_prefix_hashes(self):
        shortened = self.tape.export()
        shortened["events"] = shortened["events"][:-1]
        shortened["head"] = shortened["events"][-1]["hash"]
        valid_prefix = Tape.load(shortened)
        self.proof["signatures"].pop()
        with self.assertRaisesRegex(ValueError, "signature"):
            verify(valid_prefix, self.proof, self.pin)

    def test_rewritten_history_even_after_rehash(self):
        rewritten = Tape()
        for e in self.tape.events:
            text = "It rang once." if e["id"] == 3 else e["text"]
            rewritten.add(e["room"], e["agent"], e["parent"], e["title"], text, e["source"])
        with self.assertRaisesRegex(ValueError, "signature"):
            verify(rewritten, self.proof, self.pin)

    def test_resigning_cannot_match_old_pin(self):
        proof, new_pin = seal(self.tape)
        with self.assertRaisesRegex(ValueError, "pin"):
            verify(self.tape, proof, self.pin)
        self.assertEqual(verify(self.tape, proof, new_pin), 54)

    def test_kem_roundtrip(self):
        self.assertEqual(kem_test(), {"secret_bytes": 32, "ciphertext_bytes": 1088})
