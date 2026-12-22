"""Check the req10804 source claims without applying or using any credentials.

Usage: python3 verify_posting.py official-fr.html official-default.html
The arguments are HTTP response bodies from the official URLs in README.md.
Failure can indicate a later source change; inspect the new page rather than
treating a failed historical check as evidence that the present page is wrong.
"""
import argparse
import hashlib
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path


class JsonScripts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_json = False
        self.blocks = []

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            self.in_json = dict(attrs).get("type", "").lower() == "application/ld+json"
            if self.in_json:
                self.blocks.append("")

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_json = False

    def handle_data(self, data):
        if self.in_json:
            self.blocks[-1] += data


def verify(path):
    raw = path.read_bytes()
    page = raw.decode("utf-8")
    parser = JsonScripts()
    parser.feed(page)
    ads = [json.loads(block) for block in parser.blocks]
    ad = next(a for a in ads if isinstance(a, dict) and a.get("@type") == "JobPosting")
    desc = " ".join(html.unescape(re.sub(r"<[^>]*>", " ", ad["Description"])).split())
    checks = {
        "requisition": re.search(r'"reqid"\s*:\s*"10804"', page) is not None,
        "posted": ad["DatePosted"] == "2026-11-13T00:00:00",
        "intro_deadline": "jusqu'au 31 janvier 2027" in desc,
        "later_deadline": "Date limite de candidature au 15 février 2027" in desc,
        "metadata_expiry": ad["ValidThrough"] == "2027-01-14T00:00:00",
        "master_transcripts": "relevés de notes de master" in desc,
        "writing_sample": "échantillon d’écriture" in desc,
        "supervisor_letter": "lettre d’engagement" in desc,
        "project_limit": "10 pages maximum, bibliographie comprise" in desc,
        "full_cv": "CV complet" in desc,
    }
    failures = [k for k, v in checks.items() if not v]
    print(path.name, hashlib.sha256(raw).hexdigest(),
          f"{len(checks) - len(failures)}/{len(checks)} passed")
    if failures:
        raise SystemExit("Changed or missing: " + ", ".join(failures))


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("files", nargs="+", type=Path)
    for f in args.parse_args().files:
        verify(f)
