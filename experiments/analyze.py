# Score every group under each weight pair and the min-max baseline,
# compare everything to min-sum, and save a table and one plot.

import json
import os

import matplotlib.pyplot as plt
import pandas as pd

from selector import mean_absolute_deviation, select_best, select_minmax

WEIGHTS = [0, 0.5, 1, 2]        # values tried for both alpha and beta
MAX_TOTAL_INCREASE = 10         # percent of extra total travel we accept


# 1. Load the saved route matrices and pick a venue with every method
rows = []

for name in sorted(os.listdir("experiments/data/matrices")):
    f = open("experiments/data/matrices/" + name)
    matrix = json.loads(f.read())
    f.close()
    times = matrix["times"]

    # Min-sum (alpha = beta = 0) is what everything is compared to.
    base_venue = select_best(times, 1.0, 0, 0)
    base = times[base_venue]

    picks = {}
    for alpha in WEIGHTS:
        for beta in WEIGHTS:
            picks[f"alpha={alpha}, beta={beta}"] = select_best(times, 1.0, alpha, beta)
    picks["min-max"] = select_minmax(times)

    for method, venue in picks.items():
        t = times[venue]
        rows.append({
            "group": matrix["group_id"],
            "method": method,
            "venue": venue,
            "total": sum(t),
            "longest": max(t),
            "mad": mean_absolute_deviation(t),
            "total_increase_pct": (sum(t) - sum(base)) / sum(base) * 100,
            "longest_reduction_pct": (max(base) - max(t)) / max(base) * 100,
            "changed": venue != base_venue,
        })

# Save every row so we can look up individual groups later.
df = pd.DataFrame(rows)
df.to_csv("experiments/results/results.csv", index=False)


# 2. Average each method over all groups
summary = df.drop(columns=["group", "venue"]).groupby("method", sort=False).mean()
summary["changed"] = summary["changed"] * 100
print(summary.round(2).to_string())


# 3. Choose the weights
# Largest average longest-trip reduction while total travel goes up
# by at most MAX_TOTAL_INCREASE percent.
weights = summary.drop("min-max")
within_budget = weights[weights["total_increase_pct"] <= MAX_TOTAL_INCREASE]
best = within_budget["longest_reduction_pct"].idxmax()
print("\nChosen weights:", best)

chosen = summary.loc[best]
min_sum = summary.loc["alpha=0, beta=0"]
min_max = summary.loc["min-max"]


# 4. Success criteria
print("\nShorter longest trip than min-sum:", chosen["longest"] < min_sum["longest"])
print("Lower MAD than min-sum:", chosen["mad"] < min_sum["mad"])
print("Longest trip within 10% of min-max:", chosen["longest"] <= 1.10 * min_max["longest"])
print("Less total travel than min-max:", chosen["total"] < min_max["total"])


# 5. Groups where the chosen weights changed the venue
# Useful for picking a demo example.
changed = df[(df["method"] == best) & df["changed"]]
print("\nGroups where the chosen weights picked a different venue than min-sum:")
print(changed[["group", "longest_reduction_pct", "total_increase_pct"]].round(0))


# 6. Tradeoff plot
plt.figure(figsize=(7, 5))
plt.scatter(weights["total_increase_pct"], weights["longest_reduction_pct"], color="gray")
plt.scatter(chosen["total_increase_pct"], chosen["longest_reduction_pct"],
            color="green", marker="*", s=200, label="chosen: " + best)
plt.scatter(min_max["total_increase_pct"], min_max["longest_reduction_pct"],
            color="red", marker="s", label="min-max baseline")
plt.axvline(MAX_TOTAL_INCREASE, color="gray", linestyle="--")
plt.xlabel("Extra total travel vs. min-sum (%)")
plt.ylabel("Shorter longest trip vs. min-sum (%)")
plt.title("Efficiency vs. fairness across weight settings")
plt.legend()
plt.savefig("experiments/results/tradeoff.png", dpi=150)

print("\nSaved results.csv and tradeoff.png")
