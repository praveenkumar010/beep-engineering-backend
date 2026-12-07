from copy import deepcopy
from fastapi.testclient import TestClient
from app import app
from jobfeed.feed import load, search, is_fresher, fresher_feed, dedupe

JOBS = [
    {"id": "1", "company": "Acme", "title": "Data Analyst", "city": "PUNE", "experience": "0-2 yrs", "posted_on": "2026-11-01"},
    {"id": "2", "company": "Orbit", "title": "Business Analyst", "city": "Pune", "experience": "1-3 years", "posted_on": "2026-11-20"},
    {"id": "3", "company": "Quanta", "title": "Data Analyst", "city": "Bangalore", "experience": "5+ years", "posted_on": "2026-11-25"},
    {"id": "4", "company": "Kite", "title": "Backend Developer", "city": "Bengaluru", "experience": "Internship", "posted_on": "2026-11-15"},
    {"id": "5", "company": "ACME", "title": "DATA ANALYST", "city": "pune", "experience": "0-2 yrs", "posted_on": "2026-11-01"},
]


def ids(jobs):
    return [j["id"] for j in jobs]


def test_default_freshers_sorted_and_unique():
    assert ids(search(JOBS)) == ["2", "4", "1"]


def test_combined_filters():
    assert ids(search(JOBS, city="  pUnE ", role_contains=" ANALYST ")) == ["2", "1"]


def test_city_alias_and_non_fresher_option():
    assert ids(search(JOBS, city="BANGALORE", fresher_only=False)) == ["3", "4"]


def test_no_matches_and_empty_input():
    assert search(JOBS, role_contains="astronaut") == []
    assert search([]) == []


def test_no_input_mutation():
    original = deepcopy(JOBS)
    result = search(JOBS)
    result[0]["city"] = "Changed"
    assert JOBS == original


def test_aliases_deduplicate():
    first = dict(JOBS[3], city="Bangalore")
    assert len(dedupe([first, JOBS[3]])) == 1


def test_default_matches_fresher_feed():
    assert search(JOBS) == sorted(fresher_feed(JOBS), key=lambda j: j["posted_on"], reverse=True)


def test_actual_dataset():
    jobs = load()
    assert len(jobs) == 325
    results = search(jobs)
    assert results and all(is_fresher(j) for j in results)
    assert len(results) == len(dedupe(results))


def test_http_combined_filters():
    response = TestClient(app).get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert response.status_code == 200
    expected = search(load(), city="Pune", role_contains="analyst")
    assert expected
    assert response.json() == expected


def test_http_all_jobs_and_validation():
    client = TestClient(app)
    response = client.get("/jobs", params={"fresher_only": "false"})
    assert response.status_code == 200
    assert response.json() == search(load(), fresher_only=False)
    assert client.get("/jobs?fresher_only=invalid").status_code == 422
