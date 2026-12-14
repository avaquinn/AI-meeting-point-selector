# Collect one route matrix per group and save each to matrices/<group id>.json.
# Groups that already have a file are skipped.

import json
import os

from places import get_slo_venues
from routes import get_route_matrix

# Wednesday Dec 2, 2026 at 5:30 p.m. Pacific.
DEPARTURE_TIME = "2026-12-03T01:30:00Z"
LIMIT = None

venues = get_slo_venues(path="experiments/data/venues.json")   # loads venues.json

f = open("experiments/data/groups.json")
groups = json.loads(f.read())
f.close()

if LIMIT is not None:
    groups = groups[:LIMIT]

for group in groups:
    path = "experiments/data/matrices/" + group["id"] + ".json"

    # Skip groups we already collected.
    if os.path.exists(path):
        print(group["id"], "already collected, skipping")
        continue

    origins = [member["location"] for member in group["members"]]
    times = get_route_matrix(origins, venues, DEPARTURE_TIME)

    result = {
        "group_id": group["id"],
        "departure_time": DEPARTURE_TIME,
        "times": times,
    }

    f = open(path, "w")
    f.write(json.dumps(result, indent=2))
    f.close()

    print(group["id"], ":", len(times), "of", len(venues), "venues reachable")
