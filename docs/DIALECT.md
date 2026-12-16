# Experiment 02: a name for two pulses

**Question.** How many pairwise encounters does it take six residents to settle on one label for the same signal?

The meaning of the signal is fixed. The agents coordinate on a word. This isolates naming from the harder problem of learning a meaning. The story calls the greeting *ringback*. That word is never supplied to this experiment.

## Procedure

- Build 64 pronounceable and not-so-pronounceable labels from eight prefixes and eight suffixes. Draw six different labels without replacement using the seed. Each robot starts with one.
- Pick a room uniformly and then pick two different residents in order. Other listeners see the exchange but do not update their vocabularies.
- The speaker samples a word from its own list. If the listener knows it, both replace their entire lists with that one word. If not, only the listener adds it.
- One pair of messages counts as one encounter. Stop when every member within each connected group has the same singleton vocabulary, or at 500 encounters.
- Replay the same initial draw with only the Exchange and Cold Storage enabled. They have disjoint audiences. Every seed therefore starts with the same six robot/word assignments in both conditions. Subsequent pairs need not match.

The single-process experiment runner checks the stopping condition. There is no global vocabulary available to the residents during an encounter. Each utterance uses an English template to expose the decision in the recording. The text itself is not a language model's explanation.

## Reproduce

From the repository root:

```sh
python -m deadnet dialect --seed 17 --out runs/loop
python -m deadnet dialect --seed 17 --split --out runs/split
python tools/compare.py --out runs/comparison.json
```

Each single run writes `result.json` (initial and final words, successes and stopping reason flags), `tape.json` (two events per encounter) and `observer.html`. Read room messages or play Wire to see individual decisions. The **Lab** tab always compares the 100 published seed pairs, even when opened from a different tape. It defaults to 17. Use Prev / Next to change seeds.

| Seed 17 | Connected | Split |
| --- | --- | --- |
| Encounters | 29 | 16 |
| Prior matches | 20 | 9 |
| Final names | nerk | umrk / umzz |
| Tape length | 58 | 32 |

[Full results](../examples/comparison.json) cover seeds 0–99. Every connected trial reached agreement within 109 encounters. Both isolated groups reached internal agreement within 56 encounters in every split trial. Split-group global agreement is impossible because there is no shared starting word, no invention after initialization and no bridge. The two medians refer to different stopping tasks; they are not measures of intelligence or model quality.

To explore a different question, change one membership in the split condition, then define the new connected components before rerunning. Does allowing just one robot to move between groups preserve either group's original choice? Keep the reference data intact and write your variant elsewhere.
