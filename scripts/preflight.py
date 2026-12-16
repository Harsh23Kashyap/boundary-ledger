"""Published calibration examples only; no registered census outcomes."""
from pathlib import Path
import json
from model import descriptor, old_initial, old_compose, brr_initial, brr_compose, gamma
root = Path(__file__).resolve().parents[1]
xy = descriptor(False, (2, 4))
x = descriptor(False, (2, 0))
row = descriptor(True, (0, 0))
old = [old_initial(a, b) for a, b in [(xy, x), (x, row), (row, xy)]]
brr = [brr_initial(a, b) for a, b in [(xy, x), (x, row), (row, xy)]]
assert all(e is not None for e in old+brr)
assert old_compose(old_compose(old[0],old[1]),old[2]) is not None
assert old_compose(old[0],old_compose(old[1],old[2])) is None
assert brr_compose(brr_compose(brr[0],brr[1]),brr[2]) is None
assert brr_compose(brr[0],brr_compose(brr[1],brr[2])) is None
# Source optional/absent example: mutually incompatible optional x fields
# preserve absence on the right instead of forgetting x into an unknown row.
a = (True, (3,7)); b = (True, (5,7)); need = descriptor(False,(2,0));empty=descriptor(False,(0,0))
e1=brr_initial(a,a);e2=brr_initial(b,b);e3=brr_initial(need,empty)
assert brr_compose(brr_compose(e1,e2),e3) is None
assert brr_compose(e1,brr_compose(e2,e3)) is None
report={'passed':True,'scope':'Only published width-hiding/nonassociativity and optional/absence fixtures; no census outcomes','outer_initial_normalization_retained':True}
(root/'PREFLIGHT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
