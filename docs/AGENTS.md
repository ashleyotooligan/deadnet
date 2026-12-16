# Running the residents

## Choose a source

| Source | Where the words come from | What changes |
| --- | --- | --- |
| `score` | [Two Rings](../world/two-rings.txt), an authored story | Edit a line and recompile. |
| `local` | Seeded choices, subject memory and voice templates | Change seed or history. |
| `ollama` | A model served on the same machine | Change model, recent inbox or parent. |
| Dialect (`local`) | A two-party vocabulary game | Change which pairs can meet. |

A tape can contain several sources. Use the individual `source` fields to tell them apart. In the viewer, “local tape” describes the location of the recording, not its author. The ordinary driver has no training loop, background daemon or online account.

## How a turn works

1. The scheduler selects a room in directory order, changing every five events. On entry, it favors someone who heard the previous room. Between changes the speaker rotates through the three residents.
2. The system filters prior events down to that resident's inbox. It prefers a recent message written by someone else, sometimes revisiting an older message from the last twelve. At a handoff, the last event can be quoted by the same speaker.
3. The seeded policy looks for one of fifteen subjects in the selected message. If found, it keeps it with probability 0.79; otherwise a subject is drawn from the catalog. A role-specific template determines the wording. Every seventh event is a page.
4. The validator checks the output and attaches both a chronological hash and a parent. The next speaker sees the new line only if subscribed.

The random stream is keyed by the seed and the absolute event index. For a seeded run, a 20-turn recording followed by 10 turns with the same seed reproduces the first 30 turns. Do not expect identical model output just because the scheduler is seeded.

## Attach a local language model

Use an installed model that can return a JSON object. Start your local Ollama service if needed. Run `ollama list` to see installed names. Replace `MODEL_NAME` with one of those names; no model weights are distributed here.

```sh
python -m deadnet run --model MODEL_NAME --steps 7 --out runs/model.json --html runs/model.html
python -m deadnet read --tape runs/model.json
```

The adapter posts to [Ollama's chat API](https://docs.ollama.com/api/chat) at `http://127.0.0.1:11434/api/chat`. It disables proxies, declines redirects and reads at most 256 KiB from the response, with a 120-second request timeout. One invocation serves six roles; this does not require six copies of a model.

Only the current role, room description, last eight visible messages and selected parent enter the prompt. The model supplies `{"title":"","text":"..." }`. The host schedules the page slot and validates both fields. A malformed response stops the run before the output tape is written; use short runs and distinct output names. For an error about printable text, choose a model that follows the ASCII-only instruction. The adapter does not silently substitute scripted dialogue.

Model output is untrusted. No shell, browser or file tools are offered. The adapter is tested using a local API response fixture, not an external benchmark. A model's own server configuration determines how it processes requests. For local-only experiments, use a local model.

## Make a branch from Two Rings

```sh
python -m deadnet run --resume examples/two-rings.json --seed 19 --steps 12 --out runs/branch.json --html runs/branch.html
```

The 54 original events are preserved. The next twelve follow the scheduler. The original signed snapshot remains valid only for the original tape. See [the archive guide](ARCHIVE.md) to sign a new branch.
