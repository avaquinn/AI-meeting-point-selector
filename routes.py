# Google Routes API wrapper


import os

import requests
from dotenv import load_dotenv

MATRIX_URL = "https://routes.googleapis.com/distanceMatrix/v2:computeRouteMatrix"
FIELD_MASK = (
    "originIndex,destinationIndex,duration,distanceMeters,status,condition"
)

load_dotenv()


def get_routes(origins, candidate):
    """
    Calculate driving routes from all origins to one candidate.

    origins:
        List of (latitude, longitude) tuples.

    candidate:
        Dictionary containing:
        {
            "name": str,
            "id": str,
            "location": (latitude, longitude)
        }

    Returns:
        List of route dictionaries ordered by origin:
        [
            {"time": minutes, "distance": meters},
            ...
        ]

        Returns None if any origin has no valid route.
    """

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY is missing. "
            "Copy .env.example to .env and fill it in."
        )

    if not origins:
        raise ValueError("At least one origin is required.")

    # Convert origin coordinates to Google waypoints.
    origin_waypoints = [
        {
            "waypoint": {
                "location": {
                    "latLng": {
                        "latitude": lat,
                        "longitude": lng,
                    }
                }
            }
        }
        for lat, lng in origins
    ]

    # Use the Google Place ID returned by places.py.
    destination_waypoints = [
        {
            "waypoint": {
                "placeId": candidate["id"]
            }
        }
    ]

    request_body = {
        "origins": origin_waypoints,
        "destinations": destination_waypoints,
        "travelMode": "DRIVE",
        "routingPreference": "TRAFFIC_AWARE",
    }

    response = requests.post(
        MATRIX_URL,
        headers={
            "Content-Type": "application/json",
            "X-Goog-Api-Key": api_key,
            "X-Goog-FieldMask": FIELD_MASK,
        },
        json=request_body,
        timeout=30,
    )

    response.raise_for_status()

    elements = response.json()

    # Create an ordered list of routes.
    routes = [None] * len(origins)

    for element in elements:
        if element.get("condition") != "ROUTE_EXISTS":
            return None

        origin_index = element.get("originIndex")

        if (
            not isinstance(origin_index, int)
            or not 0 <= origin_index < len(origins)
        ):
            raise ValueError(
                "Invalid origin index in Routes API response."
            )

        duration = element.get("duration")
        distance = element.get("distanceMeters")

        if duration is None or distance is None:
            return None

        # Convert Google's duration string to minutes.
        seconds = float(duration.removesuffix("s"))

        routes[origin_index] = {
            "time": seconds / 60,
            "distance": distance,
        }

    # Ensure every traveler has a valid route.
    if any(route is None for route in routes):
        return None

    return routes

def get_route_matrix(origins, venues, departure_time):
    """
    One Routes API request for a whole group.

    origins:
        List of (latitude, longitude) tuples.

    venues:
        List of dictionaries from places.py:
        {"name": str, "id": str, "location": (lat, lng)}

    departure_time:
        A future time in UTC, e.g. "2026-12-09T01:30:00Z"
        (Tuesday Dec 8, 5:30 p.m. Pacific).

    Returns:
        {place_id: [minutes for each origin]}
        Venues that anyone cannot reach are left out.
    """

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY is missing. "
            "Copy .env.example to .env and fill it in."
        )

    origin_waypoints = [
        {
            "waypoint": {
                "location": {
                    "latLng": {"latitude": lat, "longitude": lng}
                }
            }
        }
        for lat, lng in origins
    ]

    # Every venue goes in the same request.
    destination_waypoints = [
        {"waypoint": {"placeId": venue["id"]}}
        for venue in venues
    ]

    request_body = {
        "origins": origin_waypoints,
        "destinations": destination_waypoints,
        "travelMode": "DRIVE",
        "routingPreference": "TRAFFIC_AWARE",
        "departureTime": departure_time,
    }

    response = requests.post(
        MATRIX_URL,
        headers={
            "Content-Type": "application/json",
            "X-Goog-Api-Key": api_key,
            "X-Goog-FieldMask": FIELD_MASK,
        },
        json=request_body,
        timeout=30,
    )

    response.raise_for_status()

    # Start with an empty slot for every person at every venue.
    times = {}
    for venue in venues:
        times[venue["id"]] = [None] * len(origins)

    # Fill in each slot from the response.
    for element in response.json():
        # Skip elements with an error or no route.
        if element.get("status", {}).get("code", 0) != 0:
            continue
        if element.get("condition") != "ROUTE_EXISTS":
            continue

        duration = element.get("duration")
        if duration is None:
            continue

        # Google may leave out an index when it is 0.
        origin_index = element.get("originIndex", 0)
        destination_index = element.get("destinationIndex", 0)

        place_id = venues[destination_index]["id"]
        seconds = float(duration.removesuffix("s"))
        times[place_id][origin_index] = seconds / 60

    # Keep only venues that every person can reach.
    feasible = {}
    for place_id, minutes in times.items():
        if None not in minutes:
            feasible[place_id] = minutes

    return feasible