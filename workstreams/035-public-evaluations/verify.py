"""Check scoped metadata; --online verifies published bytes without persisting them."""
import argparse
import csv
import hashlib
import json
import re
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
API = "https://opendata.afd.fr/api/explore/v2.1/catalog/datasets/"

def rows(name):
    with (HERE / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))

def read(url):
    with urllib.request.urlopen(url, timeout=90) as response:
        return response.read()

def require(condition, message):
    if not condition:
        raise ValueError(message)

def check_pdf(source):
    raw = read(source["pdf_url"])
    require(raw.startswith(b"%PDF") and len(raw) == int(source["bytes"])
            and hashlib.sha256(raw).hexdigest() == source["pdf_sha256"],
            f'PDF changed: {source["project_id"]}')

def main(online):
    sample, sources = rows("sample.tsv"), rows("sources.tsv")
    ids = {r["project_id"] for r in sample}
    require(len(sample) == len(sources) == len(ids) == 7, "wrong sample size")
    require(ids == {r["project_id"] for r in sources}, "sample/source mismatch")
    require(all(all(r.values()) for r in sample + sources), "empty field")
    require(all(re.fullmatch(r"[0-9a-f]{64}", r["pdf_sha256"]) and
                r["pdf_url"].startswith("https://www.afd.fr/") and
                int(r["physical_pages"]) >= 2 for r in sources), "invalid source")
    if online:
        records = json.loads(read(API + "evaluations-retrospectives-publiques-projet/exports/json"))
        counts = Counter((r["autorisation_de_publication"], bool(r["lien_vers_fiche_de_performance"])) for r in records)
        observed = (len(records), len({r["id_projet"] for r in records}), len({r["lien_vers_fiche_de_performance"] for r in records if r["lien_vers_fiche_de_performance"]}))
        require(observed == (528, 507, 365) and counts == {("OUI", True): 515, ("OUI", False): 3, ("NON", False): 10}, f"registry coverage changed: {observed} {counts}")
        for row in sources:
            require(any(r["id_projet"] == row["project_id"] and r["lien_vers_fiche_de_performance"] == row["landing_url"] for r in records), "registry link changed: " + row["project_id"])
        data = json.loads(read(API + "les-projets-de-l-afd/exports/json?select=iati_identifier%2Ctitle_narrative%2Cdate%2Cdate_dachevement"))
        identifiers = {r["iati_identifier"] for r in data}
        exact = {k for k in ids if "FR-3-" + k in identifiers}
        require(exact == {"CGH1109"}, f"exact matches changed: {exact}")
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(check_pdf, sources))
    print(f"PASS: {len(ids)} case records, " + ("registry counts, links, exact joins and PDF hashes" if online else "source pointers and structural checks"))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--online", action="store_true")
    main(parser.parse_args().online)
