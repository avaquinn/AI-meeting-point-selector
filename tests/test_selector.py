# Unit tests for scoring, ties, baselines and missing routes.
# Run from the project folder with python3 -m pytest tests/test_selector.py
# None of these tests call the Google APIs.

import pytest

from search import find_best_meeting_point
from selector import mean_absolute_deviation, score, select_best, select_minmax


def test_score_matches_hand_calculation():
    # total = 24, mean = 6, MAD = (2 + 2 + 0 + 0) / 4 = 1, max = 8, N = 4
    # J = 24 + 0.7 * 4 * 1 + 0.3 * 4 * 8 = 24 + 2.8 + 9.6 = 36.4
    times = [8, 4, 6, 6]
    assert score(times, 1.0, 0.7, 0.3) == pytest.approx(36.4)


def test_equal_times_have_zero_mad():
    assert mean_absolute_deviation([10, 10, 10]) == 0


def test_exact_tie_goes_to_lower_place_id():
    times = {"B": [10, 10], "A": [10, 10]}
    assert select_best(times) == "A"
    assert select_minmax(times) == "A"


def test_min_sum_and_min_max_baselines():
    # A has the lowest total (22), B has the shortest longest trip (12).
    times = {"A": [2, 20], "B": [12, 12]}
    assert select_best(times, 1.0, 0, 0) == "A"   # min-sum (alpha = beta = 0)
    assert select_minmax(times) == "B"            # min-max


def test_unreachable_venue_is_skipped():
    candidates = [
        {"name": "Reachable", "id": "A", "location": (35.28, -120.66)},
        {"name": "Unreachable", "id": "B", "location": (35.28, -120.66)},
    ]

    def fake_get_routes(origins, candidate):
        if candidate["id"] == "B":
            return None
        return [{"time": 10, "distance": 1000}, {"time": 10, "distance": 1000}]

    origins = [(35.30, -120.66), (35.27, -120.67)]
    best = find_best_meeting_point(origins, candidates, fake_get_routes)
    assert best["candidate"]["id"] == "A"