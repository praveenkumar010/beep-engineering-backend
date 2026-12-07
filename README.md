# Pehla Kadam — Job Feed Search API

Backend track for Beep's engineering hiring task. This project fixes the original fresher feed and exposes a searchable JSON API using the supplied 325 fictional job posts.

## Run locally

Requires Python 3.10 or newer. From the repository root:

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn app:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive Swagger UI.

## API

`GET /jobs` returns a JSON array sorted by `posted_on` descending.

| Parameter | Default | Behavior |
| --- | --- | --- |
| `city` | omitted | Case-insensitive exact city match after alias normalization |
| `q` | omitted | Case-insensitive substring match against the job title |
| `fresher_only` | `true` | Include only jobs accepting 0 or 1 years; set `false` to include all experience levels |

Examples:

- `/jobs`
- `/jobs?city=Pune&q=analyst`
- `/jobs?city=Bangalore&fresher_only=false`

No matches return `[]`. Invalid boolean values return HTTP 422. The dataset is loaded once at startup; restart the server to reload changed data.

## Implementation

- Normalize city names before alias lookup and duplicate comparison.
- Parse the lowest numeric experience requirement, preserving fresher/internship behavior.
- Deduplicate by normalized company, title and city, independent of URL tracking parameters. Preserve the first occurrence, matching the starter's original policy.
- Filter cleaned jobs and sort by ISO-format posting date. Input records are not modified.
- Keep the existing public functions, original tests and dataset.

For n input records and m matches, search takes O(n + m log m) time and O(n) auxiliary space (treating field lengths as bounded).

## Verification

Original baseline: 3 failures. After fixes: all 3 original tests and 10 new search/API tests pass. On the supplied data, 325 input posts become 231 unique posts, 164 of which qualify under the default fresher filter. The example query `city=Pune&q=analyst` returns one matching job.

## Optional hosting

For a Python-capable host, install with `pip install -r requirements.txt` and use `uvicorn app:app --host 0.0.0.0 --port $PORT` as the start command (configure the host's port variable). No live deployment has been verified. Hidden hiring-team tests have not been run.

See `NOTES.md` for the short change log and `AI_PROMPTS.md` for AI assistance disclosure.
