"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from pathlib import Path

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}


def load(path=None):
    if path is None:
        path = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    c = city.strip().casefold()
    return CITY_ALIASES.get(c, c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def dedupe(jobs):
    """Remove repeated company + title + city; keep the first occurrence."""
    seen, out = set(), []
    for j in jobs:
        k = (j["company"].strip().casefold(),
             j["title"].strip().casefold(),
             normalize_city(j["city"]).casefold())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Return unique matching jobs, newest first, without mutating the input."""
    target_city = normalize_city(city) if city and city.strip() else None
    query = role_contains.strip().casefold() if role_contains else ""
    results = []
    for j in dedupe(jobs):
        if fresher_only and not is_fresher(j):
            continue
        cleaned_city = normalize_city(j["city"])
        if target_city and cleaned_city != target_city:
            continue
        if query and query not in j["title"].casefold():
            continue
        results.append(dict(j, city=cleaned_city))
    # The supplied dataset uses ISO YYYY-MM-DD dates, which sort lexically.
    return sorted(results, key=lambda j: j.get("posted_on", ""), reverse=True)
