"""Issue 9. A closed-form test for action use under matched histories."""
from itertools import product
from statistics import mean


def pairs():
    # A width-seven ring excludes boundary clipping and ambiguous transitions.
    for before, now in product(range(7), repeat=2):
        yield (before, now), {a: (now+a) % 7 for a in (-1, 1)}


def evaluate(predict):
    matched, swapped, switches, both = [], [], [], []
    for history, gold in pairs():
        out = {a: predict(history, a) for a in (-1, 1)}
        assert all(y in range(7) for y in out.values())
        matched.extend(out[a] == gold[a] for a in gold)
        swapped.extend(out[-a] == gold[a] for a in gold)
        switches.append(out[-1] != out[1])
        both.append(out == gold)
    return tuple(map(mean, (matched, swapped, switches, both)))


if __name__ == "__main__":
    cases = {
        "correct": (lambda h, a: (h[-1]+a) % 7, (1, 0, 1, 1)),
        "inverted": (lambda h, a: (h[-1]-a) % 7, (0, 1, 1, 0)),
        "always_right": (lambda h, a: (h[-1]+1) % 7, (.5, .5, 0, 0)),
        "persistence": (lambda h, a: h[-1], (0, 0, 0, 0)),
    }
    print("policy matched swapped switch both_correct")
    for name, (fn, expected) in cases.items():
        observed = evaluate(fn)
        assert observed == expected, name
        print(name, *observed)
