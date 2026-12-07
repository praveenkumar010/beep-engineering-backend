"""HTTP interface for the job feed."""
from fastapi import FastAPI
from jobfeed.feed import load, search

app = FastAPI(title="Pehla Kadam Job Feed", version="1.0.0")
JOBS = load()


@app.get("/jobs")
def get_jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    """Search job titles and cities; default to fresher-eligible jobs."""
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
