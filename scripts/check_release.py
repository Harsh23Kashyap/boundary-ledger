"""Run source/projection checks and compare a fresh exact finite census."""
from pathlib import Path
import subprocess,sys,json
R=Path(__file__).resolve().parents[1]
for command in [['scripts/check_site.py'],['scripts/check.py','analysis/first'],['scripts/collect.py','--out','analysis/fresh'],['scripts/check.py','analysis/fresh']]:
    subprocess.run([sys.executable,*command],cwd=R,check=True)
files=['cases.jsonl','catalog.json','mapping-checks.json','summary.json','TERMINAL.json']
checks={n:(R/'analysis/first'/n).read_bytes()==(R/'analysis/fresh'/n).read_bytes() for n in files}
(R/'analysis/fresh/EXACT_REPEAT.json').write_text(json.dumps(checks,indent=2)+'\n')
assert all(checks.values()),checks
print('Fresh full finite census byte-identical; saved science/projection checked')
