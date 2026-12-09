"""Render a local email draft; never send or publish automatically."""
import argparse, html, json
from pathlib import Path
from urllib.parse import urljoin
ROOT = Path(__file__).resolve().parents[1]
BASE = "https://roberta-baldassarre.github.io/la-trottola/"
SLOTS = {"day":"A day away","weekend":"A weekend","long-weekend":"A long weekend","week":"A whole week","hike":"A new hike","playground":"A new playground"}
def render(edition, ready=False):
    items = edition["items"]
    if len(items)!=6 or set(i["slot"] for i in items)!=set(SLOTS):
        raise ValueError("Exactly one item per editorial slot required")
    if ready and (edition["status"]!="approved" or not all(i.get("verified") is True for i in items)):
        raise ValueError("Editorial approval and verification required")
    blocks=[]
    labels={"firsthand":"From our travels","community":"Recommended by our community","research":"On our radar"}
    for slot,label in SLOTS.items():
        i=next(i for i in items if i["slot"]==slot)
        url=i["url"]
        provenance=labels.get(i.get("experience"))
        if provenance is None:
            raise ValueError("Editorial provenance required")
        if not url.endswith(".html") or "/" in url or not (ROOT/"la-trottola"/url).is_file():
            raise ValueError("Invalid or missing guide: "+url)
        blocks.append(f'<tr><td style="padding:36px 0;border-top:1px solid #deded8"><p style="color:#a34432;font:12px Arial">{html.escape(label.upper())}</p><h2 style="font:26px Georgia;color:#394d35">{html.escape(i["title"])}</h2><p>{html.escape(i["description"])}</p><p style="font:italic 13px Georgia;color:#62685c">{html.escape(provenance)}</p><a style="color:#394d35" href="{html.escape(urljoin(BASE,url),quote=True)}">Discover the itinerary &rarr;</a></td></tr>')
    warning="" if ready else "<p>EDITORIAL DRAFT — NOT FOR SENDING</p>"
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"></head><body style="background:#ffffff;color:#34382f;font:16px Georgia"><table role="presentation" width="100%" cellspacing="0" cellpadding="0"><tr><td align="center"><table role="presentation" width="100%" style="max-width:600px" cellpadding="16"><tr><td><div style="text-align:center;padding:36px 0"><h1 style="font:normal 30px Arial;letter-spacing:5px;margin:0">LA TROTTOLA</h1><p style="font:italic 14px Georgia">family adventures, from the Bay Area and beyond</p></div><h2 style="font:normal 32px Georgia;text-align:center">The Thursday Edit.</h2><p style="text-align:center">Six little escapes, near and far.</p>'+warning+'</td></tr>'+''.join(blocks)+'<tr><td><p>Until our next little adventure.</p><p>With love, La Trottola</p><p>Mailing provider must insert unsubscribe link and sender postal address before delivery.</p></td></tr></table></td></tr></table></body></html>'
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--edition",default="sample-01")
    p.add_argument("--output",required=True)
    p.add_argument("--approved-only",action="store_true")
    a=p.parse_args()
    data=json.loads((ROOT/"la-trottola/assets/newsletter-editions.json").read_text())
    edition=next(e for e in data["editions"] if e["id"]==a.edition)
    Path(a.output).write_text(render(edition,a.approved_only),encoding="utf-8")
if __name__=="__main__": main()
