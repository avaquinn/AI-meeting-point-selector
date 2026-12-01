# Score every group under each weight pair and the min-max baseline,
# compare everything to min-sum, and save a table and one plot.
# Run with:  python3 analyze.py

import csv
import json
import os
from statistics import mean

import matplotlib.pyplot as plt

from selector import mean_absolute_deviation, select_best, select_minmax

WEIGHTS = [0, 0.5, 1, 2]        # values tried for both alpha and beta
MAX_TOTAL_INCREASE = 10         # percent of extra total travel we accept


# Total, longest trip and MAD for one venue's travel times.
def measures(times):
    return sum(times), max(times), mean_absolute_deviation(times)


# ---------- 1. Load the saved route matrices ----------
matrices = []
for name in sorted(os.listdir("matrices")):
    if name.endswith(".json"):
        f = open("matrices/" + name)
        matrices.append(json.loads(f.read()))
        f.close()

print(len(matrices), "groups loaded")


# ---------- 2. Pick a venue with every method, for every group ----------
rows = []

for matrix in matrices:
    times = matrix["times"]

    # Min-sum (alpha = beta = 0) is what everything is compared to.
    min_sum_venue = select_best(times, 1.0, 0, 0)
    base_total, base_longest, base_mad = measures(times[min_sum_venue])

    methods = []
    for alpha in WEIGHTS:
        for beta in WEIGHTS:
            name = f"alpha={alpha}, beta={beta}"
            methods.append((name, select_best(times, 1.0, alpha, beta)))
    methods.append(("min-max", select_minmax(times)))

    for method, venue in methods:
        total, longest, mad = measures(times[venue])
        rows.append({
            "group": matrix["group_id"],
            "method": method,
            "venue": venue,
            "total": total,
            "longest": longest,
            "mad": mad,
            "total_increase_pct": (total - base_total) / base_total * 100,
            "longest_reduction_pct": (base_longest - longest) / base_longest * 100,
            "mad_reduction": base_mad - mad,
            "changed": venue != min_sum_venue,
        })

# Save every row so we can look up individual groups later.
f = open("results.csv", "w", newline="")
writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
writer.writeheader()
writer.writerows(rows)
f.close()


# ---------- 3. Average each method over all groups ----------
method_names = []
for row in rows:
    if row["method"] not in method_names:
        method_names.append(row["method"])

summary = []
for method in method_names:
    method_rows = [r for r in rows if r["method"] == method]
    summary.append({
        "method": method,
        "total": mean(r["total"] for r in method_rows),
        "longest": mean(r["longest"] for r in method_rows),
        "mad": mean(r["mad"] for r in method_rows),
        "total_increase_pct": mean(r["total_increase_pct"] for r in method_rows),
        "longest_reduction_pct": mean(r["longest_reduction_pct"] for r in method_rows),
        "mad_reduction": mean(r["mad_reduction"] for r in method_rows),
        "changed_pct": sum(r["changed"] for r in method_rows) / len(method_rows) * 100,
    })

print()
print(f"{'method':<22}{'total':>8}{'longest':>9}{'MAD':>7}"
      f"{'total +%':>10}{'longest -%':>12}{'changed %':>11}")
for s in summary:
    print(f"{s['method']:<22}{s['total']:>8.1f}{s['longest']:>9.1f}{s['mad']:>7.2f}"
          f"{s['total_increase_pct']:>10.1f}{s['longest_reduction_pct']:>12.1f}"
          f"{s['changed_pct']:>11.0f}")


# ---------- 4. Choose the weights ----------
# Largest average longest-trip reduction while total travel goes up
# by at most MAX_TOTAL_INCREASE percent. Ties go to larger MAD reduction.
best = None
for s in summary:
    if s["method"] == "min-max":
        continue
    if s["total_increase_pct"] > MAX_TOTAL_INCREASE:
        continue
    if best is None:
        best = s
    elif s["longest_reduction_pct"] > best["longest_reduction_pct"]:
        best = s
    elif (s["longest_reduction_pct"] == best["longest_reduction_pct"]
          and s["mad_reduction"] > best["mad_reduction"]):
        best = s

min_sum = summary[0]          # alpha=0, beta=0 is always first
min_max = summary[-1]         # min-max is always last

print()
print("Chosen weights:", best["method"])


# ---------- 5. Success criteria ----------
print()
print("Shorter longest trip than min-sum:",
      best["longest"] < min_sum["longest"])
print("Lower MAD than min-sum:",
      best["mad"] < min_sum["mad"])
print("Longest trip within 10% of min-max:",
      best["longest"] <= 1.10 * min_max["longest"])
print("Less total travel than min-max:",
      best["total"] < min_max["total"])


# ---------- 6. Groups where the chosen weights changed the venue ----------
# Useful for picking a demo example.
print()
print("Groups where the chosen weights picked a different venue than min-sum:")
for r in rows:
    if r["method"] == best["method"] and r["changed"]:
        print(" ", r["group"], f"(longest trip {r['longest_reduction_pct']:.0f}% shorter,"
              f" total {r['total_increase_pct']:.0f}% longer)")


# ---------- 7. Tradeoff plot ----------
plt.figure(figsize=(7, 5))

for s in summary:
    if s["method"] == "min-max":
        plt.scatter(s["total_increase_pct"], s["longest_reduction_pct"],
                    color="red", marker="s", label="min-max baseline")
    elif s["method"] == best["method"]:
        plt.scatter(s["total_increase_pct"], s["longest_reduction_pct"],
                    color="green", marker="*", s=200, label="chosen: " + s["method"])
    else:
        plt.scatter(s["total_increase_pct"], s["longest_reduction_pct"], color="gray")

plt.axvline(MAX_TOTAL_INCREASE, color="gray", linestyle="--", linewidth=1)
plt.xlabel("Extra total travel vs. min-sum (%)")
plt.ylabel("Shorter longest trip vs. min-sum (%)")
plt.title("Efficiency vs. fairness across weight settings")
plt.legend()
plt.tight_layout()
plt.savefig("tradeoff.png", dpi=150)

print()
print("Saved results.csv and tradeoff.png")