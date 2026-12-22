"""Reproduce the 2026-12-22 comparison. Stdlib only. No application endpoint is used."""
from argparse import ArgumentParser
from hashlib import sha256
from html import unescape
from pathlib import Path
import json
import re
from urllib.request import urlopen

IDS = (10804, 10806, 10823)
URL = "https://afd.csod.com/ux/ats/careersite/5/home/requisition/{}?c=afd&lang=fr-FR"


def inspect(raw):
    docs = [json.loads(s) for s in re.findall(
        r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>',
        raw.decode("utf-8"), flags=re.I | re.S)]
    doc, = [d for d in docs if d.get("@type") == "JobPosting"]
    # Insert spaces at markup boundaries, decode entities, collapse Unicode whitespace.
    body = " ".join(unescape(re.sub(r"<[^>]+>", " ", doc["Description"])).split())
    m = re.search(r"(?:[Dd]ossiers.{0,70}?)jusqu'au ([^.]+)\.", body)
    items = re.search(r"(- Un CV complet\..*?échantillon d’écriture.*?\)\.)", body)
    return {
        "title": doc["Title"], "posted": doc["DatePosted"], "valid": doc["ValidThrough"],
        "opening_value": m[1] if m else None,
        "feb_line": bool(re.search(r"Date limite.{1,30}15 février 2027", body)),
        "faq_residue": bool(re.search(r"inactif sur.{1,28}les autres\.", body)),
        "lag_6_12": "six mois à un an" in body,
        "10_incl": bool(re.search(r"10 pages.{1,24}bibliographie comprise", body)),
        "12_15_excl": "12 à 15 pages maximum" in body and "hors annexes et bibliographie" in body,
        "dossier_digest": sha256(items[1].encode()).hexdigest() if items else None,
        "raw_sha256": sha256(raw).hexdigest(), "text_sha256": sha256(body.encode()).hexdigest()
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--capture-dir", type=Path, required=True,
                        help="private local directory, outside the repository")
    parser.add_argument("--fetch", action="store_true",
                        help="fetch official pages; refuse to overwrite existing snapshots")
    args = parser.parse_args()
    rows = {}
    for i in IDS:
        path = args.capture_dir / f"{i}.html"
        if args.fetch:
            args.capture_dir.mkdir(parents=True, exist_ok=True)
            if path.exists():
                raise FileExistsError(path)
            with urlopen(URL.format(i), timeout=40) as response:
                raw = response.read()
            with path.open("xb") as f:
                f.write(raw)
        rows[i] = inspect(path.read_bytes())
    print(json.dumps(rows, indent=2, ensure_ascii=False))
    assert [rows[i]["opening_value"] for i in IDS] == ["31 janvier 2027", None, "XXX"]
    assert all(r["feb_line"] and r["faq_residue"] for r in rows.values())
    assert [r["10_incl"] for r in rows.values()] == [True, False, True]
    assert [r["12_15_excl"] for r in rows.values()] == [False, True, False]
    assert [r["lag_6_12"] for r in rows.values()] == [True, False, True]
    assert rows[10804]["dossier_digest"] and rows[10804]["dossier_digest"] == rows[10823]["dossier_digest"]
    assert [r["posted"] for r in rows.values()] == [
        "2026-11-13T00:00:00", "2026-11-13T00:00:00", "2026-11-25T00:00:00"]
    assert [r["valid"] for r in rows.values()] == [
        "2027-01-14T00:00:00", "2027-01-14T00:00:00", "2027-01-20T23:59:59"]
    print("PASS: December 22 snapshot checks (not a check that applications are accepted).")


if __name__ == "__main__":
    main()
