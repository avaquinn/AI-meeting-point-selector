from statistics import mean

def main():
    times = [20, 21, 19, 20]
    print("MAD:", mean_absolute_deviation(times))
    print("Score:", score(times))


def score(times,
          total_weight=1.0,
          fairness_weight=0.7,
          worst_weight=0.3):

    total = sum(times)
    mad = mean_absolute_deviation(times)
    worst = max(times)

    n = len(times)

    return (
        total_weight * total
        + fairness_weight * n * mad
        + worst_weight * n * worst
    )

# Calculate mean absolute deviation from the mean.
def mean_absolute_deviation(times):
    if not times:
        raise ValueError("Travel times cannot be empty.")

    avg = mean(times)
    return mean(abs(t - avg) for t in times)

# Decide if venue "new" beats venue "best".
def is_better(new, best):
    if new["score"] != best["score"]:
        return new["score"] < best["score"]
    if new["total"] != best["total"]:
        return new["total"] < best["total"]
    if new["worst"] != best["worst"]:
        return new["worst"] < best["worst"]
    return new["id"] < best["id"]

# Score every venue and return the place ID of the best one.
def select_best(times_by_venue,
                total_weight=1.0,
                fairness_weight=0.7,
                worst_weight=0.3):
    best = None

    for place_id, times in times_by_venue.items():
        current = {
            "id": place_id,
            "score": score(times, total_weight, fairness_weight, worst_weight),
            "total": sum(times),
            "worst": max(times),
        }

        if best is None or is_better(current, best):
            best = current

    if best is None:
        return None
    return best["id"]

# Min-max baseline
def select_minmax(times_by_venue):
    best_id = None
    best_worst = None
    best_total = None

    for place_id, times in times_by_venue.items():
        worst = max(times)
        total = sum(times)

        if best_id is None:
            better = True
        elif worst != best_worst:
            better = worst < best_worst
        elif total != best_total:
            better = total < best_total
        else:
            better = place_id < best_id

        if better:
            best_id = place_id
            best_worst = worst
            best_total = total

    return best_id

if __name__ == "__main__":
    main()
