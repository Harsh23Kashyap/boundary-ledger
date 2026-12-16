"""Run the complete registered census; inspect results only after terminal."""
from pathlib import Path
from itertools import product
import argparse, hashlib, json
from model import (DESCRIPTORS, gamma, old_initial, old_compose, brr_initial,
                   brr_compose, relational, relation_size, difference, first_pair,
                   exact_path)
ROOT = Path(__file__).resolve().parents[1]


def collect(out):
    out.mkdir(parents=True, exist_ok=False)
    evidences = [None]
    evidence_ids = {None: 0}
    relations = []
    relation_ids = {}
    def eid(e):
        if e not in evidence_ids:
            evidence_ids[e] = len(evidences)
            evidences.append(e)
        return evidence_ids[e]
    def rid(r):
        if r not in relation_ids:
            relation_ids[r] = len(relations)
            relations.append(r)
        return relation_ids[r]
    initials = {(i,j): (old_initial(a,b), brr_initial(a,b), gamma((a,b)))
                for i,a in enumerate(DESCRIPTORS) for j,b in enumerate(DESCRIPTORS)}
    totals = dict(all_chains=0, adjacent_inconsistent=0, primary_chains=0,
                  old_association_disagreements=0, brr_association_disagreements=0,
                  old_left_spurious_cases=0, old_right_spurious_cases=0,
                  old_left_missed_cases=0, old_right_missed_cases=0,
                  brr_left_spurious_cases=0, brr_right_spurious_cases=0,
                  brr_left_missed_cases=0, brr_right_missed_cases=0,
                  exact_valid_cases=0)
    with (out/'cases.jsonl').open('w') as stream:
        for case_id, path in enumerate(product(range(18), repeat=4)):
            totals['all_chains'] += 1
            init = [initials[(path[k],path[k+1])] for k in range(3)]
            failed = [k for k,v in enumerate(init) if v[0] is None]
            assert all((v[0] is None)==(v[1] is None)==(not any(v[2])) for v in init)
            if failed:
                totals['adjacent_inconsistent'] += 1
                row={'id':case_id,'initial_failure':failed}
            else:
                totals['primary_chains'] += 1
                o,b,concrete=zip(*init)
                outputs=[old_compose(old_compose(o[0],o[1]),o[2]),
                         old_compose(o[0],old_compose(o[1],o[2])),
                         brr_compose(brr_compose(b[0],b[1]),b[2]),
                         brr_compose(b[0],brr_compose(b[1],b[2]))]
                exact=relational(relational(concrete[0],concrete[1]),concrete[2])
                totals['exact_valid_cases'] += bool(any(exact))
                totals['old_association_disagreements'] += outputs[0]!=outputs[1]
                totals['brr_association_disagreements'] += outputs[2]!=outputs[3]
                errors=[];witnesses=[]
                for name,e in zip(['old_left','old_right','brr_left','brr_right'],outputs):
                    extra=difference(gamma(e),exact);missing=difference(exact,gamma(e))
                    errors.append([relation_size(extra),relation_size(missing)])
                    totals[name+'_spurious_cases'] += bool(any(extra))
                    totals[name+'_missed_cases'] += bool(any(missing))
                    witnesses.append(first_pair(extra))
                row={'id':case_id,'evidence':[eid(e) for e in outputs],
                     'exact_relation':rid(exact),'errors':errors,
                     'spurious_witness':witnesses,'exact_path':exact_path(concrete)}
            stream.write(json.dumps(row,separators=(',',':'))+'\n')
    # Extra mappings are registered diagnostic inputs, not source-descriptor outcomes.
    mappings=(1,2,4,6,3,5,7)
    mapping_rows=[]
    for fields in product(mappings,repeat=4):
        types=[(False,(v,1)) for v in fields]
        e=brr_initial(types[0],types[1]);f=brr_initial(types[2],types[3])
        expected=relational(gamma(e),gamma(f));actual=gamma(brr_compose(e,f))
        mapping_rows.append({'mappings':list(fields),'matches':actual==expected,
                             'spurious':relation_size(difference(actual,expected)),
                             'missed':relation_size(difference(expected,actual))})
    (out/'mapping-checks.json').write_text(json.dumps(mapping_rows,separators=(',',':'))+'\n')
    (out/'catalog.json').write_text(json.dumps({'descriptors':DESCRIPTORS,'evidence':evidences,
                                               'relations':relations},separators=(',',':'))+'\n')
    totals['mapping_checks']=len(mapping_rows)
    totals['mapping_mismatches']=sum(not row['matches'] for row in mapping_rows)
    totals['scope']='Registered finite flat-record semantic census, not a full calculus proof or runtime benchmark.'
    (out/'summary.json').write_text(json.dumps(totals,indent=2)+'\n')
    files=['cases.jsonl','catalog.json','mapping-checks.json','summary.json']
    terminal={'complete':True,'files':{n:hashlib.sha256((out/n).read_bytes()).hexdigest() for n in files}}
    (out/'TERMINAL.json').write_text(json.dumps(terminal,indent=2)+'\n')
    print('COLLECTION TERMINAL',totals['all_chains'],flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True)
    collect(parser.parse_args().out)
