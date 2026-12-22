"""Offline structural and provenance checks. Requires a checkout of the cited workstreams."""
import csv
import hashlib
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPECTED = {str(i).zfill(3) for i in range(34, 52)}
CLASSES = {"record_exact", "document_verified", "schema_only", "context_only", "unresolved", "not_permitted"}
COLS = "id evidence_ws left_unit right_unit status cardinality key_or_gate bounded_evidence time_rule access_rule permitted_use".split()

def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))

def require(value, msg):
    if not value:
        raise ValueError(msg)

def check(rows, sources, root=ROOT):
    require(len(rows) > 0 and list(rows[0]) == COLS, "unexpected matrix columns")
    require(all(set(r) == set(COLS) and all((v or "").strip() for v in r.values()) for r in rows), "missing or extra cell")
    require(len({r["id"] for r in rows}) == len(rows), "duplicate edge identifier")
    require({r["status"] for r in rows} == CLASSES, "unrecognised or missing evidence class")
    require({i for r in rows for i in r["evidence_ws"].split(",")} == EXPECTED, "source coverage/membership")
    require(all(r["cardinality"] in {"1:N", "M:N", "N:1_possible", "1:N_possible", "sample_pairs", "N:1_if_verified", "conditional", "not_applicable"} for r in rows), "unknown cardinality")
    index = {r["id"]:r for r in rows}
    hard = {"AF3":"unresolved","DV1":"unresolved","DV2":"unresolved","LE3":"unresolved","HH1":"context_only","MC1":"context_only","MC2":"context_only","LB1":"context_only","WG1":"context_only","EN1":"not_permitted"}
    require(all(index.get(k, {}).get("status") == v for k,v in hard.items()), "protected inferential boundary changed")
    require(len(sources) == len(EXPECTED) and {s["ws"] for s in sources} == EXPECTED, "missing or duplicate source")
    for s in sources:
        require(re.fullmatch(r"workstreams/" + s["ws"] + r"-[a-z0-9-]+/README\.md", s["path"]), "unexpected source path")
        data = (root / s["path"]).read_bytes()
        got = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        require(got == s["git_blob_sha1"], f"source revision changed: {s['path']}")
    return len(rows), len(sources)

if __name__ == "__main__":
    n, m = check(read("join_matrix.tsv"), read("sources.tsv"))
    print(f"PASS: {n} typed edges; {m} pinned source notes; protected inference boundaries intact.")
