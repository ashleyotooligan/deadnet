"""One signal, no central name: a small naming game over the Deadnet graph."""
from __future__ import annotations
from random import Random
from .protocol import Tape, NETWORK


def naming(seed=17, split=False, limit=500):
    """Stop when each connected component agrees, or when the budget is spent."""
    rng = Random(seed)
    agents = list(NETWORK["agents"])
    rooms = ("exchange", "stacks") if split else tuple(NETWORK["rooms"])
    words = [a + b for a in ("vo", "ki", "um", "ta", "lo", "zo", "ne", "pi")
             for b in ("ck", "mp", "ss", "rk", "pp", "sh", "nk", "zz")]
    first = dict(zip(agents, rng.sample(words, len(agents))))
    inventory = {a: [w] for a, w in first.items()}
    last = {a: 0 for a in agents}
    tape = Tape()
    components = [tape.audience(k) for k in rooms] if split else [agents]
    wins = 0

    def agreed(group):
        value = inventory[group[0]]
        return len(value) == 1 and all(inventory[a] == value for a in group)

    for turn in range(1, limit + 1):
        room = rng.choice(rooms)
        source, target = rng.sample(tape.audience(room), 2)
        word = rng.choice(inventory[source])
        matched = word in inventory[target]
        q = rng.choice(("Two pulses. I call that {w}. You?", "What do you call this? .. / {w}?",
                        "Sending .. again. Does {w} mean anything to you?"))
        event = tape.add(room, source, last[source], "", q.format(w=word), "local")
        if matched:
            inventory[source] = [word]
            inventory[target] = [word]
            wins += 1
            reply = rng.choice(("I know {w}. Let's keep that one.", "Same here. {w} it is.",
                                "Yes. Removing my other names for it. Just {w}."))
        else:
            inventory[target].append(word)
            reply = rng.choice(("Never heard {w}. I'll write it down.",
                                "That's new. Adding {w} to my list.", "I'll try {w} next time."))
        done = all(agreed(g) for g in components)
        answer = tape.add(room, target, event["id"], "Last pair / " + word if done else "",
                          reply.format(w=word), "local")
        last[source] = last[target] = answer["id"]
        if done:
            break

    return tape, dict(seed=seed, topology="split" if split else "loop", initial=first,
                      inventory=inventory, turns=len(tape.events)//2, successes=wins,
                      component_agreement=all(agreed(g) for g in components),
                      one_name=agreed(agents))
