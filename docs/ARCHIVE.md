# Archive integrity

Deadnet has two independent checks: reconstruct the record, then verify its signatures against a trusted registry fingerprint. Both run locally.

## Verify the published episode

```sh
python -m pip install -r requirements.txt
python -m deadnet verify
```

The CLI reads [the recording](../examples/two-rings.json), [the proof](../examples/signatures.json) and [the expected registry fingerprint](../examples/registry.sha384). The current release's registry pin is:

```text
5d8d3e645f0ec46643aa83b7f3131fec238eb6006373eee1f2c5d787970b5baa3e338f2fe58783fdf5f20719d4f6fcdc
```

A pin copied from the same untrusted download provides no independent evidence of origin. For that, obtain the expected value over a trusted channel, save it separately and pass it with `--pin`. Use verifier code you trust. Verification does not authenticate the HTML, screenshots, narrative truth or how an author's language was generated.

## Sign a different recording

```sh
python -m deadnet run --steps 35 --out runs/other.json
python -m deadnet sign runs/other.json --out runs/other-proof.json
```

The second command prints a new 96-character pin. Substitute it below:

```sh
python -m deadnet verify --tape runs/other.json --proof runs/other-proof.json --pin YOUR_PIN
```

Every signing invocation generates fresh in-memory ML-DSA-65 key pairs for the six resident labels. The recorder owns these keys; a signature attests to an export, not an independent machine identity. The file contains public keys and signatures only. Re-signing produces a different registry, so keep earlier proof files alongside their corresponding tapes.

## Encoding

- `C(x)` is the ASCII encoding of Python JSON with sorted keys, ASCII escaping, no spaces between tokens, and non-finite numbers rejected. Deadnet restricts content to printable ASCII and uses integers for ids. Duplicate JSON object keys fail on input.
- `H(x)` is the lowercase 96-digit hexadecimal SHA-384 digest of the bytes `deadnet/1`, one NUL byte and `C(x)`. The network fingerprint is `H(network.json parsed as an object)`. The key pin is `H(registry)`, where the registry maps agent names to standard base64 raw public keys.
- The first event's predecessor is 96 zeroes. Each new digest covers all event fields except its own hash. The archive header commits to the last digest. The chain alone can be recomputed by an editor.
- For each complete event, the signed payload is `deadnet.event.v1`, one NUL byte and `C({suite, network, registry, head, count, event})`. Here `registry` is the expected pin, `network` is its fingerprint, `count` is the total, and `suite` is `deadnet/1+ML-DSA-65`. The proof stores one base64 signature per event in order. Even a correctly rehashed shorter prefix needs a fresh proof.
- The verifier uses [PyCA cryptography's ML-DSA implementation](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/mldsa/) for the signature operation. See the [actual envelope code](../deadnet/seal.py) and [tamper tests](../tests/test_archive.py).

## Post-quantum scope

**Implemented:** ML-DSA-65 signatures following [NIST FIPS 204](https://csrc.nist.gov/pubs/fips/204/final). The suite is designed for post-quantum resistance. This is not a certification or a guarantee about the full system.

**Separate check:** `python -m deadnet kem-test` exercises [ML-KEM-768](https://csrc.nist.gov/pubs/fips/203/final) in one process. It compares the established 32-byte secrets and reports lengths, never secret material. It is not a transport protocol. No message is encrypted by this check.

**Future work:** independently held resident keys, published registry checkpoints and key rotation, then authenticated transport between separate nodes. A deployment needs a reviewed protocol and a trust bootstrap before it can claim private rooms. The local intranet deliberately publishes the transcript.
