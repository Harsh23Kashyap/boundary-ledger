"""Verify the complete browser projection against sealed experimental files."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1]
for name,sha in json.loads((R/'SCIENTIFIC_SEALS.json').read_text()).items():
    assert hashlib.sha256((R/name).read_bytes()).hexdigest()==sha,name
raw=(R/'site/data.json').read_bytes();data=json.loads(raw)
assert data['catalog']==json.loads((R/'analysis/first/catalog.json').read_text())
assert data['summary']==json.loads((R/'analysis/first/summary.json').read_text())
assert data['cases']==[json.loads(line) for line in (R/'analysis/first/cases.jsonl').read_text().splitlines()]
sha=hashlib.sha256(raw).hexdigest();assert (R/'site/data.sha256').read_text().strip()==sha
assert sha in (R/'site/app.mjs').read_text()
html=(R/'site/index.html').read_text()
for identifier in ['ui-content','app-style','ui-edit-bar','ui-editor-modal','ui-toolbar']:
    assert f'id="{identifier}"' in html,identifier
print(json.dumps({'passed':True,'projected_cases':len(data['cases']),'all_scientific_seals_unchanged':True,'data_sha256':sha},indent=2))
