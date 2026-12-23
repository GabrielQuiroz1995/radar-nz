# Radar NZ

Try the grouping and analytics behind Radar NZ with three synthetic ads. Two sources list the same role. Matching uses title, company and location. Anonymous employers and ambiguous same-source matches stay separate.

![Project preview](preview.png)

## Data flow

```mermaid
flowchart LR
  A[SQLite fixtures] --> B[Group listings]
  B --> C[Job search]
  B --> D[Compass counts]
```

## Run and test

Use Python 3.11+ in a virtual environment. Open http://127.0.0.1:8000/docs and try GET /api/jobs?q=react and GET /api/compass. This API sample uses in-memory SQLite. Production uses PostgreSQL. The illustrated frontend, live collectors and private searches are excluded.

```sh
python -m pip install -r requirements.txt
python -m unittest
python -m uvicorn api:app --host 127.0.0.1
```

[Explore the projects and production architecture](https://gabrielquiroz1995.github.io/gabriel-portfolio/)
