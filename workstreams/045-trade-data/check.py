"""One optional no-key preview; publishes neither values nor raw payload."""
import hashlib
import json
import sys
import urllib.request
from pathlib import Path
from urllib.parse import parse_qs, urlparse

root = Path(__file__).resolve().parent
r = json.loads((root / 'preview_receipt.json').read_text())
p = parse_qs(urlparse(r['query']).query)
assert r['http_status'] == 200 and r['rows'] == 1 and r['nbytes'] > 0
assert len(r['sha256']) == 64 and all(c in '0123456789abcdef' for c in r['sha256'])
assert all(p[k] == [str(v)] for k,v in r['keys'].items())
assert r['flags']['classificationCode'] == 'H5' and r['flags']['qtyUnitAbbr'] is None
s = json.loads((root / 'sources.json').read_text())
assert len(s) == len({a['id'] for a in s}) == 10
assert all(a['url'].startswith('https://') and a['date'] == r['date'] and ((a.get('bytes',0)>0 and len(a.get('sha256',''))==64) or 'private_copy_status' in a) for a in s)
print('PASS: receipt identity, units/flags, ten-source evidence register')
if sys.argv[1:] == ['--live']:
    with urllib.request.urlopen(r['query'], timeout=30) as response:
        assert response.status == 200
        data = response.read(100_001)
    assert len(data) < 100_001
    obj = json.loads(data)
    assert not obj.get('error') and obj.get('count') == len(obj['data']) == 1
    row = obj['data'][0]
    assert all(row[k] == v for k,v in (r['keys'] | r['flags']).items())
    assert all(row[k] is not None for k in r['non_null'])
    assert not set(r['no_keys']).intersection(row)
    normalized = json.dumps(obj['data'],sort_keys=True,separators=(',', ':')).encode('utf-8')
    assert hashlib.sha256(normalized).hexdigest() == r['repeat_audit']['canonical_data_sha256'], 'Observation changed; inspect before updating pinned receipt'
    raw_hash = hashlib.sha256(data).hexdigest()
    print('PASS: live observation identity, fields and canonical observation hash')
    print('Whole response identical to first retrieval:', raw_hash == r['sha256'], 'bytes:', len(data), 'SHA-256:', raw_hash)
elif sys.argv[1:]:
    raise SystemExit('Usage: python3 check.py [--live]')
