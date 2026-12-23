"""Local fixture edition. No portal access or persistent user data."""
from fastapi import FastAPI
from contextlib import contextmanager
import sqlite3

app = FastAPI(title="Radar NZ sample")
ADS = [
 ("a", "seek", "Java Developer", "Example A", "Auckland", "Java and SQL"),
 ("b", "linkedin", "Java Developer", "Example A", "Auckland", "Java and React"),
 ("c", "trademe", "Data Analyst", "Example B", "Auckland", "Python and SQL"),
]

@contextmanager
def connect():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    try:
        db.execute("CREATE TABLE daily_ads (id,source,title,company,location,description,day,detailed)")
        db.execute("CREATE TABLE daily_runs (source,day,status)")
        db.executemany("INSERT INTO daily_ads VALUES (?,?,?,?,?,?,'2026-01-01',1)", ADS)
        yield db
    finally:
        db.close()


def group_jobs(jobs):
    groups = {}
    for job in jobs:
        key = tuple((job[field] or '').strip().casefold() for field in ('title','company','location'))
        if not all(key) or key[1] in ('private advertiser','confidential','anonymous'):
            key = job['id']
        groups.setdefault(key, []).append(job)
    for group in groups.values():
        if len({j['source'] for j in group}) != len(group):
            for item in group:
                yield [item]
        else:
            yield group


"""Public statistics. Only scheduled observations are included."""
from collections import Counter
from datetime import date,timedelta
import re


SKILLS="SQL|Java|JavaScript|Python|C#|.NET|AWS|Azure|React|Angular|TypeScript|Docker|Kubernetes|Power BI|Databricks|PostgreSQL|Spring Boot|Snowflake|Tableau|GCP".split("|")

def summary(groups):
    with connect() as db:
        last=db.execute("SELECT max(day) FROM daily_ads WHERE source IN ('seek','trademe','linkedin')").fetchone()[0]
        if not last:
            return None
        start=(date.fromisoformat(last)-timedelta(days=29)).isoformat()
        rows=db.execute("SELECT * FROM daily_ads WHERE source IN ('seek','trademe','linkedin') AND day>=? ORDER BY day,id",(start,)).fetchall()
        partial=bool(db.execute("SELECT 1 FROM daily_runs WHERE source IN ('seek','trademe','linkedin') AND day=? AND status!='completed'",(last,)).fetchone())
    latest={r['id']:r for r in rows}
    sources, companies, skills = Counter(), Counter(), Counter()
    total=detailed=0
    for group in groups(latest.values()):
        total+=1
        sources.update(set(r['source'] for r in group))
        detailed+=int(any(r['detailed'] for r in group))
        name=group[0]['company'].strip()
        if name and name.lower() not in ('private advertiser','confidential','anonymous') and not re.search(r'@|https?://|\d{7}',name):
            companies[name]+=1
        text=' '.join(r['title']+' '+r['description'] for r in group)
        for skill in SKILLS:
            if re.search(r'(?<!\w)'+re.escape(skill)+r'(?!\w)',text,re.I):
                skills[skill]+=1
    daily=Counter(r['day'] for r in rows)
    return dict(start=start,end=last,days=len(daily),total=total,detailed=detailed,
        sources=sources.most_common(),companies=companies.most_common(5),skills=skills.most_common(8),
        partial=partial,daily=sorted(daily.items()))



@app.get("/api/compass")
def compass():
    return summary(group_jobs)


@app.get("/api/jobs")
def search(q: str = ""):
    with connect() as db:
        groups = group_jobs(db.execute("SELECT * FROM daily_ads"))
        return [dict(title=g[0]["title"], company=g[0]["company"],
                     sources=[item["source"] for item in g])
                for g in groups if any(q.casefold() in (item["title"] + " " +
                    item["description"]).casefold() for item in g)]
