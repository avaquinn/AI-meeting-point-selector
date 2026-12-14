# Geocode 30 starting locations once and save them to locations.csv.

import csv

from app import geocode

# Spread across San Luis Obispo: north (Cal Poly, Foothill),
# downtown, east (Johnson, Orcutt), south (Broad, airport),
# and west (Madonna, Laguna Lake, Los Osos Valley Rd).
LOCATIONS = [
    ("Cal Poly", "1 Grand Ave, San Luis Obispo, CA"),
    ("Grand & Slack", "Grand Ave & Slack St, San Luis Obispo, CA"),
    ("Foothill & Santa Rosa", "Foothill Blvd & Santa Rosa St, San Luis Obispo, CA"),
    ("Foothill & Patricia", "Foothill Blvd & Patricia Dr, San Luis Obispo, CA"),
    ("Highland & Patricia", "Highland Dr & Patricia Dr, San Luis Obispo, CA"),
    ("Murray & Santa Rosa", "Murray Ave & Santa Rosa St, San Luis Obispo, CA"),
    ("Chorro & Lincoln", "Chorro St & Lincoln St, San Luis Obispo, CA"),
    ("Mission Plaza", "751 Palm St, San Luis Obispo, CA"),
    ("Monterey & California", "Monterey St & California Blvd, San Luis Obispo, CA"),
    ("Marsh & Broad", "Marsh St & Broad St, San Luis Obispo, CA"),
    ("Johnson & Bishop", "Johnson Ave & Bishop St, San Luis Obispo, CA"),
    ("Johnson & Lizzie", "Johnson Ave & Lizzie St, San Luis Obispo, CA"),
    ("Laurel & Johnson", "Laurel Ln & Johnson Ave, San Luis Obispo, CA"),
    ("Augusta & Laurel", "Augusta St & Laurel Ln, San Luis Obispo, CA"),
    ("Sinsheimer Park", "Sinsheimer Park, San Luis Obispo, CA"),
    ("Johnson & Orcutt", "Johnson Ave & Orcutt Rd, San Luis Obispo, CA"),
    ("Orcutt & Laurel", "Orcutt Rd & Laurel Ln, San Luis Obispo, CA"),
    ("Orcutt & Broad", "Orcutt Rd & Broad St, San Luis Obispo, CA"),
    ("French Hospital", "French Hospital Medical Center, San Luis Obispo, CA"),
    ("Islay Hill Park", "Islay Hill Park, San Luis Obispo, CA"),
    ("Broad & South", "Broad St & South St, San Luis Obispo, CA"),
    ("Broad & Tank Farm", "Broad St & Tank Farm Rd, San Luis Obispo, CA"),
    ("SLO Airport", "901 Airport Dr, San Luis Obispo, CA"),
    ("Higuera & Prado", "S Higuera St & Prado Rd, San Luis Obispo, CA"),
    ("Higuera & Tank Farm", "S Higuera St & Tank Farm Rd, San Luis Obispo, CA"),
    ("Madonna & Higuera", "Madonna Rd & Higuera St, San Luis Obispo, CA"),
    ("Madonna Inn", "100 Madonna Rd, San Luis Obispo, CA"),
    ("Laguna Lake Park", "504 Madonna Rd, San Luis Obispo, CA"),
    ("LOVR & Madonna", "Los Osos Valley Rd & Madonna Rd, San Luis Obispo, CA"),
    ("LOVR & Prefumo", "Los Osos Valley Rd & Prefumo Canyon Rd, San Luis Obispo, CA"),
]

# A rough box around San Luis Obispo, to catch bad geocoding results.
MIN_LAT, MAX_LAT = 35.21, 35.34
MIN_LNG, MAX_LNG = -120.73, -120.59

rows = []

for name, address in LOCATIONS:
    lat, lng = geocode(address)

    inside = MIN_LAT <= lat <= MAX_LAT and MIN_LNG <= lng <= MAX_LNG
    if not inside:
        print("CHECK THIS ONE, outside SLO:", name, lat, lng)

    print(f"{name}: {lat:.5f}, {lng:.5f}")
    rows.append([name, lat, lng])

f = open("experiments/data/locations.csv", "w", newline="")
writer = csv.writer(f)
writer.writerow(["name", "lat", "lng"])
writer.writerows(rows)
f.close()

print(len(rows), "locations saved to locations.csv")
