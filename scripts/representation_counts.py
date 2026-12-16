"""Derive registered representation counts from immutable saved results."""
from pathlib import Path
import csv,hashlib,json
R=Path(__file__).resolve().parents[1]
for name,sha in json.loads((R/'SCIENTIFIC_SEALS.json').read_text()).items():
    assert hashlib.sha256((R/name).read_bytes()).hexdigest()==sha
catalog=json.loads((R/'analysis/first/catalog.json').read_text())
rows=[]
for line in (R/'analysis/first/cases.jsonl').open():
    case=json.loads(line)
    if 'initial_failure' in case:
        continue
    evidence=catalog['evidence'][case['evidence'][2]]
    # Count only explicitly needed field mappings; default closed/open mappings
    # are redundant under sourceFig5.3. This does not estimate interpreter bytes.
    mappings=sum(mask != (7 if tail else 1) for tail,fields in evidence for mask in fields) if evidence else 0
    exact_pairs=sum(int(row).bit_count() for row in catalog['relations'][case['exact_relation']])
    rows.append([case['id'],exact_pairs,mappings,2 if evidence else 0])
with (R/'analysis/representation-counts.csv').open('w',newline='') as f:
    writer=csv.writer(f);writer.writerow(['case_id','exact_relation_pairs','nondefault_brr_field_mappings','brr_tail_markers']);writer.writerows(rows)
report={'primary_cases':len(rows),'exact_pair_sum':sum(r[1] for r in rows),'exact_pair_range':[min(r[1] for r in rows),max(r[1] for r in rows)],'brr_nondefault_mapping_sum':sum(r[2] for r in rows),'brr_nondefault_mapping_range':[min(r[2] for r in rows),max(r[2] for r in rows)],'brr_tail_marker_sum':sum(r[3] for r in rows),'units_are_different':True,'runtime_or_memory_measurement':False,'scope':'Representation counts only. Exact pairs and symbolic mapping slots are different units, not measured bytes, speed, stack usage or a new bound.'}
(R/'analysis/REPRESENTATION_COUNTS.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
