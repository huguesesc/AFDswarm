#!/usr/bin/env python3
"""Descriptive reporting-boundary diagnostic for two preselected IDs, not another selection."""
import calendar, collections, datetime, hashlib, json, sys, urllib.request as u, urllib.parse as p
from xml.etree import ElementTree as ET
def profile(s):
    url=s["registry"]["resource"]
    with u.urlopen(url,timeout=45) as r:
        b=r.read(4_000_001); exact_download=r.geturl().split("?")[0]
    assert len(b)<=4_000_000 and hashlib.sha256(b).hexdigest()==s["sources"][url]["sha256"], "publisher vintage differs; repeat the whole audit, do not mix vintages"
    t=ET.fromstring(b); assert t.tag=="iati-activities"
    ids={c for v in s["cases"].values() for c in v["sampled_concours"]}
    rows=[datetime.date.fromisoformat(x.find("transaction-date").get("iso-date")) for a in t.findall("iati-activity") if a.findtext("iati-identifier") in ids for x in a.findall("transaction") if x.find("transaction-type").get("code")=="3"]
    return {"xml_version":t.get("version"),"generated_datetime_as_published":t.get("generated-datetime"),"versioned_xml":exact_download,"count_type3_dates":len(rows),"month_end_count":sum(d.day==calendar.monthrange(d.year,d.month)[1] for d in rows),"year_end_count":sum((d.month,d.day)==(12,31) for d in rows),"dates_histogram":dict(sorted(collections.Counter(map(str,rows)).items()))}
if __name__=="__main__":
    print(json.dumps(profile(json.load(open(sys.argv[1]))),indent=2,sort_keys=True))
