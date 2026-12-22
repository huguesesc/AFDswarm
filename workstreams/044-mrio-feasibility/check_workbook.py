"""Validate the public OECD 2026 regular ICIO metadata only (standard library)."""
import argparse, hashlib, io, json, pathlib, urllib.request, xml.etree.ElementTree as ET, zipfile

URL = "https://webfs-sti.oecd.org/files/STI-PIE/ICIO/2026/ReadMe_ICIO_small.xlsx"
EXPECTED_SHA256 = "2808e636bcf94390f379e4d55db954aaf900d6231dac76814d5e715614e8608f"
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

def inspect(blob):
    digest = hashlib.sha256(blob).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError("Workbook changed: re-audit, do not update hash silently")
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        assert z.testzip() is None
        names = ET.fromstring(z.read("xl/workbook.xml")).findall(".//" + M + "sheet")
        rels = {r.get("Id"):r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        strings = ["".join(t.text or "" for t in item.iter(M+"t")) for item in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        def read_cells(name):
            path = rels[next(s.get(R+"id") for s in names if s.get("name")==name)]
            path = path.lstrip("/") if path.startswith("/") else "xl/"+path
            cells = []
            for c in ET.fromstring(z.read(path)).iter(M+"c"):
                v = c.findtext(M+"v")
                if v is not None:
                    cells.append(strings[int(v)] if c.get("t") == "s" else v)
            return set(cells)
        rows = read_cells("RowItems")
        cols = read_cells("ColItems")
        targets = [f"{c}_{s}" for c in ("KEN","COL") for s in ("F","C27")]
        assert all(t in rows and t in cols for t in targets)
        assert "VA" in rows and "MOZ_F" not in rows and "MOZ_F" not in cols
        assert all(t in read_cells("Activities") for t in ("F","C27"))
        assert "current million USD" in read_cells("Structure")
        return dict(sha256=digest,bytes=len(blob),sheets=[s.get("name") for s in names],
                    verified_row_and_column_labels=targets,va_row="VA",MOZ_F_named=False)
if __name__ == "__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("workbook",nargs="?",help="optional local copy; otherwise retrieves only the public ReadMe")
    path=a.parse_args().workbook
    if path: raw=pathlib.Path(path).read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=30) as response: raw=response.read(1024*1024)
    print(json.dumps(inspect(raw),sort_keys=True))
