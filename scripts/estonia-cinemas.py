#!/usr/bin/env python3
"""What's playing in Estonian cinemas (1.11.6): Apollo Kino's MARKUS feed and TMDB's now playing for
region EE, side by side. Prints counts and titles only."""
import json, os, sys, urllib.request, xml.etree.ElementTree as ET

def get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "Reel-CI/1.11", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()

for url in ["https://www.apollokino.ee/xml/Events?listType=NowInTheatres",
            "https://www.apollokino.ee/xml/Events/?listType=NowInTheatres&includeVideos=false",
            "https://www.forumcinemas.ee/xml/Events?listType=NowInTheatres"]:
    try:
        status, body = get(url)
        root = ET.fromstring(body)
        events = [e for e in root.iter() if e.tag.endswith("Event")]
        def field(e, name):
            for c in e:
                if c.tag.endswith(name): return (c.text or "").strip()
            return ""
        films = [e for e in events if field(e, "EventType") in ("Movie", "")]
        print(f"{url}: HTTP {status}, {len(events)} events: " + "; ".join(
            f"{field(e,'Title')} / {field(e,'OriginalTitle')} ({field(e,'ProductionYear')}, {field(e,'EventType')}, {field(e,'dtLocalRelease')[:10]})"
            for e in films[:16]))
        if events: break
    except Exception as ex:
        print(f"{url}: {type(ex).__name__} {str(ex)[:120]}")

token = os.environ.get("TMDB_TOKEN", "")
if token:
    status, body = get("https://api.themoviedb.org/3/movie/now_playing?region=EE&page=1",
                       {"Authorization": f"Bearer {token}", "Accept": "application/json"})
    data = json.loads(body)
    print(f"TMDB now playing EE: {data.get('total_results')} films; " + "; ".join(f"{m['title']} ({m.get('release_date','')[:4]})" for m in data.get('results', [])[:14]))
