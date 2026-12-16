"""Independent finite-relation audit. Does not import model or collector."""
from pathlib import Path
from itertools import product
from functools import cache
import json,sys,hashlib
R=Path(__file__).resolve().parents[1];O=Path(sys.argv[1]);catalog=json.loads((O/'catalog.json').read_text())
# Different concrete encoding: absence0, Int1, Bool2. Source masks decode separately.
worlds=tuple(product(range(3),repeat=3));bit=(1,2,4)
desc=[(tail,tuple((7 if tail else 1) if v==0 else v for v in fs))
      for tail in (False,True) for fs in product((0,2,4),repeat=2)]
assert json.loads(json.dumps(desc))==catalog['descriptors']

def freeze(x):return tuple(freeze(v) for v in x) if isinstance(x,list) else x
@cache
def allowed(t):
 return frozenset(i for i,w in enumerate(worlds)
                  if all(t[1][j]&bit[w[j]] for j in range(2)) and (t[0] or w[2]==0))
@cache
def relation(e):
 if e is None:return frozenset()
 return frozenset((i,j) for i in allowed(e[0]) for j in allowed(e[1])
                  if all(y==0 or x==y for x,y in zip(worlds[i],worlds[j])))
@cache
def join(a,b):
 by_middle={}
 for j,k in b:by_middle.setdefault(j,set()).add(k)
 return frozenset((i,k) for i,j in a for k in by_middle.get(j,()))
@cache
def abstraction_old(indices):
 records=[worlds[i] for i in indices];domains={tuple(j for j,v in enumerate(w) if v) for w in records}
 tail=len(domains)>1 or any(w[2] for w in records)
 return tail,tuple((7 if tail else 1) if any(w[j]==0 for w in records)
                   else sum({bit[w[j]] for w in records}) for j in range(2))
@cache
def old_evidence(rel):
 if not rel:return None
 return abstraction_old(frozenset(i for i,j in rel)),abstraction_old(frozenset(j for i,j in rel))
@cache
def old_step(a,b):return old_evidence(join(relation(a),relation(b)))

seen=0;totals={k:0 for k in ['all_chains','adjacent_inconsistent','primary_chains','old_association_disagreements','brr_association_disagreements','old_left_spurious_cases','old_right_spurious_cases','old_left_missed_cases','old_right_missed_cases','brr_left_spurious_cases','brr_right_spurious_cases','brr_left_missed_cases','brr_right_missed_cases','exact_valid_cases']}
for line in (O/'cases.jsonl').open():
 row=json.loads(line);assert row['id']==seen;case_id=seen;seen+=1;path=[0]*4
 for k in range(3,-1,-1):path[k]=case_id%18;case_id//=18
 initial=[relation((desc[path[k]],desc[path[k+1]])) for k in range(3)]
 failed=[k for k,r in enumerate(initial) if not r];totals['all_chains']+=1
 if failed:
  assert row=={'id':row['id'],'initial_failure':failed};totals['adjacent_inconsistent']+=1;continue
 totals['primary_chains']+=1
 exact=join(join(initial[0],initial[1]),initial[2]);raw=catalog['relations'][row['exact_relation']]
 decoded=frozenset((i,j) for i,x in enumerate(raw) for j in range(27) if x&(1<<j));assert decoded==exact
 evidence=[freeze(catalog['evidence'][i]) if i else None for i in row['evidence']]
 old=[old_evidence(r) for r in initial]
 assert evidence[0]==old_step(old_step(old[0],old[1]),old[2])
 assert evidence[1]==old_step(old[0],old_step(old[1],old[2]))
 totals['old_association_disagreements']+=evidence[0]!=evidence[1]
 totals['brr_association_disagreements']+=evidence[2]!=evidence[3]
 totals['exact_valid_cases']+=bool(exact)
 for k,name in enumerate(['old_left','old_right','brr_left','brr_right']):
  actual=relation(evidence[k]);extra=actual-exact;missing=exact-actual
  assert row['errors'][k]==[len(extra),len(missing)]
  expected=list(min(extra)) if extra else None;assert row['spurious_witness'][k]==expected
  totals[name+'_spurious_cases']+=bool(extra);totals[name+'_missed_cases']+=bool(missing)
  if k>=2:assert actual==exact,('BRR mismatch',row['id'],k,len(extra),len(missing))
 witness=row['exact_path']
 if exact:
  possibilities=((a,b,c,d) for a,b in sorted(initial[0]) for bb,c in sorted(initial[1]) if bb==b for cc,d in sorted(initial[2]) if cc==c)
  assert witness==list(next(possibilities))
 else:assert witness is None
assert seen==104976
summary=json.loads((O/'summary.json').read_text())
for k,v in totals.items():assert summary[k]==v,(k,v,summary[k])
rows=json.loads((O/'mapping-checks.json').read_text());assert len(rows)==2401
# Independent per-label admissible-pair oracle: saturation of endpoint projections.
def normalize(a,b):
 pairs={(x,y) for x in range(3) for y in range(3) if a&bit[x] and b&bit[y] and (y==0 or x==y)}
 if not pairs:return None
 return sum({bit[x] for x,y in pairs}),sum({bit[y] for x,y in pairs})
def compose(a,b):
 if a is None or b is None:return frozenset()
 aa={(x,y) for x in range(3) for y in range(3) if a[0]&bit[x] and a[1]&bit[y] and (y==0 or x==y)}
 bb={(x,y) for x in range(3) for y in range(3) if b[0]&bit[x] and b[1]&bit[y] and (y==0 or x==y)}
 return frozenset((x,z) for x,y in aa for yy,z in bb if yy==y)
for row,states in zip(rows,product((1,2,4,6,3,5,7),repeat=4)):
 assert row['mappings']==list(states)
 expected=compose(normalize(*states[:2]),normalize(*states[2:]))
 if expected:
  norm=normalize(sum({bit[x] for x,y in expected}),sum({bit[y] for x,y in expected}))
  actual=frozenset((x,y) for x in range(3) for y in range(3) if norm[0]&bit[x] and norm[1]&bit[y] and (y==0 or x==y))
 else:actual=frozenset()
 assert row['matches']==(actual==expected) and row['spurious']==len(actual-expected) and row['missed']==len(expected-actual)
assert summary['mapping_checks']==2401 and summary['mapping_mismatches']==sum(not r['matches'] for r in rows)
terminal=json.loads((O/'TERMINAL.json').read_text());assert terminal['complete']
for name,sha in terminal['files'].items():assert hashlib.sha256((O/name).read_bytes()).hexdigest()==sha
print(json.dumps({'passed':True,'all_cases_checked':seen,'mapping_quadruples_checked':2401,'independent_exact_relation_and_witness_audit':True,'no_model_import':True},indent=2))
