"""Prototype: save one raw response per execution. Requires API key & network.
Not executed against live services in this report. Review source terms first.
"""
import os, json, requests
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
BASE=Path(__file__).parent / "data" / "bronze"
def persist(provider, content, ext, request_meta):
    now=datetime.now(timezone.utc)
    folder=BASE/provider/f"ingest_date={now.date()}"
    folder.mkdir(parents=True,exist_ok=True)
    run_id=now.strftime("%Y%m%dT%H%M%S")+"-"+uuid4().hex
    payload=folder/f"{run_id}.{ext}"
    payload.write_bytes(content)
    (folder/f"{run_id}.metadata.json").write_text(json.dumps({
      "provider":provider, "ingested_at":now.isoformat(),
      "request":request_meta, "payload":payload.name
    },indent=2))
    return payload

def collect_gnews():
    params={"category":"technology","country":"in","lang":"en","max":10}
    r=requests.get("https://gnews.io/api/v4/top-headlines",
       params={**params,"apikey":os.environ["GNEWS_API_KEY"]},timeout=30)
    if r.status_code!=200: raise RuntimeError(f"GNews HTTP {r.status_code}")
    if not isinstance(r.json().get("articles"),list):raise RuntimeError("Unexpected response schema")
    return persist("gnews",r.content,"json",params)

def collect_newsapi():
    params={"q":"artificial intelligence OR semiconductor","language":"en","pageSize":50}
    r=requests.get("https://newsapi.org/v2/everything",params=params,
        headers={"X-Api-Key":os.environ["NEWSAPI_KEY"]},timeout=30)
    if r.status_code!=200:raise RuntimeError(f"NewsAPI HTTP {r.status_code}")
    response=r.json()
    if response.get("status")!="ok" or not isinstance(response.get("articles"),list):raise RuntimeError("Unexpected response schema")
    return persist("newsapi",r.content,"json",params)

def collect_rss():
    feed=os.environ["NEWS_RSS_URL"] # set only to an approved public publisher feed
    r=requests.get(feed,timeout=30,headers={"User-Agent":"StudentNewsResearchPrototype/1.0"})
    if r.status_code!=200:raise RuntimeError(f"RSS HTTP {r.status_code}")
    return persist("rss",r.content,"xml",{"feed":feed})

if __name__=="__main__":
    # Run each available connector independently; never log API keys.
    for key,fn in [("GNEWS_API_KEY",collect_gnews),("NEWSAPI_KEY",collect_newsapi),("NEWS_RSS_URL",collect_rss)]:
        if os.environ.get(key):
            print(fn())
