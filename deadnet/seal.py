"""Detached post-quantum signatures, one ephemeral key per resident per export."""
import base64

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA65PrivateKey, MLDSA65PublicKey
from cryptography.hazmat.primitives.asymmetric.mlkem import MLKEM768PrivateKey

from .protocol import NETWORK, Tape, canonical, digest

SUITE = "deadnet/1+ML-DSA-65"


def b64(data):
    return base64.b64encode(data).decode("ascii")


def message(tape, anchor, event):
    return b"deadnet.event.v1\0" + canonical({
        "suite": SUITE, "network": digest(NETWORK), "registry": anchor,
        "head": tape.head, "count": len(tape.events), "event": event,
    })


def seal(tape):
    tape = Tape.load(tape.export())
    if not tape.events:
        raise ValueError("Cannot seal an empty tape")
    keys = {a: MLDSA65PrivateKey.generate() for a in NETWORK["agents"]}
    registry = {name: b64(key.public_key().public_bytes_raw()) for name, key in keys.items()}
    pin = digest(registry)
    signatures = [b64(keys[e["agent"]].sign(message(tape, pin, e))) for e in tape.events]
    return {"suite": SUITE, "keys": registry, "signatures": signatures}, pin


def verify(tape, proof, expected_pin):
    tape = Tape.load(tape.export())
    if (not isinstance(proof, dict) or set(proof) != {"suite", "keys", "signatures"}
            or proof["suite"] != SUITE or not tape.events):
        raise ValueError("Unexpected signature format or empty tape")
    if (not isinstance(proof["keys"], dict) or set(proof["keys"]) != set(NETWORK["agents"])
            or digest(proof["keys"]) != expected_pin):
        raise ValueError("Key registry does not match the trusted pin")
    sigs = proof["signatures"]
    if not isinstance(sigs, list) or len(sigs) != len(tape.events):
        raise ValueError("Wrong number of signatures")
    keys = {a: MLDSA65PublicKey.from_public_bytes(base64.b64decode(value, validate=True))
            for a, value in proof["keys"].items()}
    for e, sig in zip(tape.events, sigs):
        try:
            keys[e["agent"]].verify(base64.b64decode(sig, validate=True),
                                    message(tape, expected_pin, e))
        except InvalidSignature as err:
            raise ValueError(f"Bad signature on event {e['id']}") from err
    return len(sigs)


def kem_test():
    """A local key-establishment check; no transcript data or persistent secrets."""
    receiver = MLKEM768PrivateKey.generate()
    shared, ciphertext = receiver.public_key().encapsulate()
    if receiver.decapsulate(ciphertext) != shared:
        raise ValueError("Key encapsulation mismatch")
    return dict(ciphertext_bytes=len(ciphertext), secret_bytes=len(shared))
