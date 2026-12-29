"""Reproducible offline ETL & analytics using Python's standard library."""
import csv, json, sqlite3
from pathlib import Path
from datetime import datetime
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
from collections import Counter
P=Path(__file__).parent
def read(name):
    with (P/name).open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def write(name,rows):
    with (P/name).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def canonicalize(url):
    p=urlsplit(url.strip()); params=[(k,v) for k,v in parse_qsl(p.query,keep_blank_values=True) if not (k.lower().startswith("utm_") or k.lower() in {"fbclid","gclid"})]
    if p.scheme not in {"http","https"} or not p.netloc:raise ValueError("invalid url")
    return urlunsplit((p.scheme.lower(),p.netloc.lower(),p.path,urlencode(params),""))
annotations={r["url"]:r for r in read("demo_annotations.csv")}
raw=read("raw_articles.csv"); clean=[]; rejects=[]; duplicate=0; seen=set()
for r in raw:
    try:
        if not r["title"].strip():raise ValueError("missing title")
        dt=datetime.fromisoformat(r["published_at"].replace("Z","+00:00"))
        if dt.tzinfo is None:raise ValueError("missing timezone")
        url=canonicalize(r["url"])
    except ValueError as e:
        rejects.append({**r,"reject_reason":str(e)});continue
    if url in seen:duplicate+=1;continue
    seen.add(url)
    # Fixture labels are pre-assigned by dataset author, not AI predictions.
    label=annotations[url]
    clean.append({**r,"url":url,**label,"published_date":dt.date().isoformat()})
write("clean_articles.csv",clean);write("rejected_articles.csv",rejects)
assert len(raw)==len(clean)+duplicate+len(rejects)
db=sqlite3.connect(":memory:")
cols=list(clean[0]);db.execute("CREATE TABLE articles ("+",".join(c+" TEXT" for c in cols)+")")
db.executemany("INSERT INTO articles VALUES ("+",".join("?" for _ in cols)+")",[[r[c] for c in cols] for r in clean])
def query(sql):
    c=db.execute(sql);return [dict(zip([d[0] for d in c.description],row)) for row in c]
metrics={"data_origin":"Fictional test fixtures. Not current or real news. Sentiment is manually assigned.","raw_records":len(raw),"duplicate_records":duplicate,"rejected_records":len(rejects),"unique_articles":len(clean),"duplicate_rate_pct":round(100*duplicate/len(raw),2),"industry_counts":query("SELECT industry, COUNT(*) AS articles FROM articles GROUP BY industry ORDER BY articles DESC, industry"),"country_counts":query("SELECT event_country, COUNT(*) AS articles FROM articles GROUP BY event_country ORDER BY articles DESC,event_country"),"sentiment_counts":query("SELECT sentiment, COUNT(*) AS articles FROM articles GROUP BY sentiment ORDER BY articles DESC,sentiment"),"company_trends":query("""WITH counts AS (
SELECT company,
SUM(CASE WHEN published_date BETWEEN '2026-12-04' AND '2026-12-10' THEN 1 ELSE 0 END) AS previous_7_days,
SUM(CASE WHEN published_date BETWEEN '2026-12-11' AND '2026-12-17' THEN 1 ELSE 0 END) AS latest_7_days
FROM articles GROUP BY company)
SELECT *, ROUND(100.0*(latest_7_days-previous_7_days)/NULLIF(previous_7_days,0),1) AS growth_pct
FROM counts ORDER BY latest_7_days DESC,company"""),"topic_counts":query("SELECT topic, COUNT(*) AS articles FROM articles GROUP BY topic ORDER BY articles DESC,topic")}
(P/"metrics.json").write_text(json.dumps(metrics,indent=2),encoding="utf-8")
print(json.dumps(metrics,indent=2))
