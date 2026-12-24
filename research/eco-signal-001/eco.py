"""SYNTHETIC daily integer UTC ticks. Fixed split, empirical rates."""
from statistics import mean

SITES = ("Dinner Plain", "Batlow", "Tumut", "Wagga Wagga")


def fixture():
    weather, calls, outcomes = {}, {}, {}
    for i, site in enumerate(SITES):
        for day in range(16):
            key = site, day
            heat = (day+i) % 2
            activity = ((day//2) + i + (day//4 if i == 2 else 0)) % 2
            weather[key] = heat, day
            calls[key] = activity, day
            # Invented next-day endpoint, deliberately shares structure.
            outcomes[site, day+1] = int(heat + activity >= 2 or day == 13)
    return weather, calls, outcomes


def evaluate(weather, calls, outcomes):
    train, test = [], []
    for (site, day), (heat, issued) in weather.items():
        if issued > day:
            raise ValueError("late weather")
        i = SITES.index(site)
        control = SITES[(i-1) % 3]
        signals = [calls.get((s, day)) for s in (site, control)]
        if any(x is not None and x[1] > day for x in signals):
            raise ValueError("late biological release")
        target = outcomes.get((site, day+1))
        if target is None or heat is None or any(x is None or x[0] is None for x in signals):
            continue
        row = ((heat,), (heat, signals[0][0]), (heat, signals[1][0]), target)
        if site != SITES[-1] and day+1 < 8:
            train.append(row)
        if site == SITES[-1] and day >= 8:
            test.append(row)
    if not train or not test:
        raise ValueError("insufficient coverage")
    result = dict(source="SYNTHETIC", train=len(train), test=len(test))
    for j, name in enumerate(("weather", "bio", "wrong_site")):
        losses = []
        for row in test:
            matches = [t[-1] for t in train if t[j] == row[j]]
            p = mean(matches or [t[-1] for t in train])
            losses.append((p-row[-1])**2)
        result[name] = round(mean(losses), 6)
    return result


if __name__ == "__main__":
    print(evaluate(*fixture()))
