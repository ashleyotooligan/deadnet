# Contributing to Deadnet

A useful addition changes what a machine can hear, remember, name or publish. Start a pull request with one sentence about the question you are trying to answer and one repeatable way to observe the result.

- For a room, include an ASCII set, three listeners and a reason a message might leave the room. Keep the 101 × 37 grid intact.
- For a new episode, include its readable source, the first parent crossing a room boundary and an example trace. Label its source honestly. Keep the published tape and its proof together.
- For a policy, state what the speaker sees. Do not give the model the full observer log. Test one case where it must be unable to cite a message.
- For archive changes, document exactly what bytes are signed and test rejection of changed, reordered and shortened archives.
- For interface changes, build [the observer](docs/BUILD.md) and capture affected scenes from it. Keep the artwork in printable text.

Use `python -m unittest discover -s tests -v` and `python tools/check_links.py` from the root. Install `requirements-dev.txt` to include the signature and browser checks. Avoid committing private conversations, model weights, secrets or your working runs.
