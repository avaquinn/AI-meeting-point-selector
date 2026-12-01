# Google Places API wrapper

import json
import os

import requests
from dotenv import load_dotenv

SEARCH_URL = "https://places.googleapis.com/v1/places:searchText"
FIELD_MASK = "places.displayName,places.id,places.location,places.formattedAddress"

load_dotenv()

def find_places(query="coffee shops", max_results=10, center=None):
    """
    Search Google Places for candidate meeting locations.

    Returns a list of dictionaries containing:
        name: Place name
        id: Google Place ID
        location: (latitude, longitude)
    """

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY is missing. "
            "Copy .env.example to .env and fill it in."
        )

    request_body = {
        "textQuery": query,
        "maxResultCount": max_results,
    }

    if center is not None:
        request_body["locationBias"] = {
            "circle": {
                "center": {
                    "latitude": center[0],
                    "longitude": center[1],
                },
                "radius": 10000.0,  # 10 km
            }
        }

    response = requests.post(
        SEARCH_URL,
        headers={
            "Content-Type": "application/json",
            "X-Goog-Api-Key": api_key,
            "X-Goog-FieldMask": FIELD_MASK,
        },
        json=request_body,
        timeout=15,
    )

    # Raise an exception if the request fails.
    response.raise_for_status()

    places = response.json().get("places", [])

    candidates = []

    for place in places:
        location = place.get("location", {})

        lat = location.get("latitude")
        lng = location.get("longitude")

        if lat is None or lng is None:
            continue

        candidates.append({
            "name": place.get("displayName", {}).get(
                "text", "(no name)"
            ),
            "id": place.get("id"),
            "location": (lat, lng),
            "address": place.get("formattedAddress", "")
        })

    return candidates

def get_slo_venues(query="coffee shops in San Luis Obispo, CA",
                   path="venues.json"):
    """
    Return a fixed list of San Luis Obispo venues for the experiment.

    The first run searches Google, keeps only venues in San Luis Obispo,
    removes duplicate place IDs and saves the list to a file.
    Every later run loads that file, so all experiments use
    the same venues.
    """

    # Use the saved list if it already exists.
    if os.path.exists(path):
        f = open(path)
        venues = json.loads(f.read())
        f.close()
        return venues

    results = find_places(query=query, max_results=10)

    venues = []
    seen_ids = []

    for place in results:
        # Keep only places whose address is in San Luis Obispo.
        if ", San Luis Obispo, CA" not in place["address"]:
            continue

        # Skip a place we already have.
        if place["id"] in seen_ids:
            continue

        seen_ids.append(place["id"])
        venues.append(place)

    # Save the list so it never changes between runs.
    f = open(path, "w")
    f.write(json.dumps(venues, indent=2))
    f.close()

    return venues