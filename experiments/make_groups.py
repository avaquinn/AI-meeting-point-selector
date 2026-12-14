# Randomly pick 20 groups (5 for each size 2 to 5) from locations.csv
# and save them to groups.json.

import csv
import json
import random

SEED = 480
GROUPS_PER_SIZE = 5

# Load the 30 starting locations.
locations = []
f = open("experiments/data/locations.csv")
for row in csv.DictReader(f):
    locations.append({
        "name": row["name"],
        "location": [float(row["lat"]), float(row["lng"])],
    })
f.close()

random.seed(SEED)

groups = []

for size in [2, 3, 4, 5]:
    used = []   # groups already picked for this size, to avoid repeats
    number = 1

    while number <= GROUPS_PER_SIZE:
        members = sorted(random.sample(range(len(locations)), size))

        if members in used:
            continue
        used.append(members)

        groups.append({
            "id": f"size{size}_group{number:02d}",
            "size": size,
            "members": [locations[i] for i in members],
        })
        number += 1

f = open("experiments/data/groups.json", "w")
f.write(json.dumps(groups, indent=2))
f.close()

print(len(groups), "groups saved to groups.json")
for g in groups[:3]:
        print(g["id"], [m["name"] for m in g["members"]])
