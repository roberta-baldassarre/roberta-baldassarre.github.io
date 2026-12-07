"""Fetch public calendar events; never invent dates or prices."""
import json, datetime as dt, urllib.request, pathlib, re, html
from zoneinfo import ZoneInfo
from urllib.parse import urlencode, urlparse
zone=ZoneInfo("America/Los_Angeles")
now=dt.datetime.now(zone)
sat=now.date()+dt.timedelta(days=(5-now.weekday())%7 if now.weekday()!=6 else -1)
sun=sat+dt.timedelta(days=1)
base="https://sfchildrennature.org"
path=pathlib.Path("la-trottola/assets/weekend-events.json")
events=[]
try:
    for page in range(1,6):
        query=urlencode({"start_date":str(sat),"end_date":str(sun+dt.timedelta(days=1)),"per_page":50,"page":page})
        req=urllib.request.Request(base+"/wp-json/tribe/events/v1/events?"+query,headers={"User-Agent":"LaTrottolaCalendar/1.0","Accept":"application/json"})
        with urllib.request.urlopen(req,timeout=25) as response:
            data=json.load(response)
        for e in data["events"]:
            start=str(e.get("start_date",""))
            end=str(e.get("end_date",start))
            if not start or start[:10]>str(sun) or end[:10]<str(sat): continue
            url=e.get("url","")
            if urlparse(url).scheme!="https" or urlparse(url).hostname not in ("sfchildrennature.org","www.sfchildrennature.org"): continue
            title=html.unescape(re.sub(r"<[^>]*>","",str(e.get("title","")))).strip()
            if not title: continue
            venue=e.get("venue") or {}
            if not isinstance(venue,dict): venue={}
            events.append({"title":title,"start":start,"end":end,"all_day":bool(e.get("all_day")),"url":url,"venue":str(venue.get("venue","")),"cost":str(e.get("cost") or ""),"source":"SF Children & Nature"})
        if page>=int(data.get("total_pages",1)): break
    events=list({e["url"]:e for e in events}.values())
    events.sort(key=lambda e:e["start"])
    status="ok"
except Exception as exc:
    print("Calendar unavailable:",type(exc).__name__)
    status="unavailable"
    events=[]
payload={"updated":now.isoformat(),"weekend_start":str(sat),"weekend_end":str(sun),"status":status,"events":events}
path.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n")
