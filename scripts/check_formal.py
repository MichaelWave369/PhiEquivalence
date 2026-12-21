"""Check a Lean kernel audit receipt; no synthetic replacement for a missing proof."""
from pathlib import Path
import re
import sys
from hashlib import sha256
import json

NAMES=("equality_laws","observation_equivalence","total_composition","inverse_bijective_and_unique",
       "preserved_composes","consistent_fiber_unique_iff_kernel_trivial","observation_refinement",
       "glue_unique_on_union","rational_similarity_trace_det","finite_structure_from_witness")
ALLOWED={"propext","Classical.choice","Quot.sound"}
def audit(log):
    got={}
    for match in re.finditer(r"'PhiEquivalence\.([A-Za-z0-9_]+)' (does not depend on any axioms|depends on axioms: \[([^\]]*)\])",log,re.S):
        k=match.group(1)
        if k in got:raise ValueError("duplicate kernel witness")
        a=[] if match.group(3) is None else sorted(x.strip() for x in match.group(3).split(","))
        if set(a)-ALLOWED:raise ValueError(f"unapproved axiom for {k}: {a}")
        got[k]=a
    if tuple(got)!=NAMES:raise ValueError("missing, reordered, or extra theorems")
    return got

if __name__=="__main__":
    log=Path(sys.argv[1]).read_text(encoding="utf-8")
    src=Path(sys.argv[2]).read_bytes()
    if re.search(rb"\b(?:sorry|admit|axiom|unsafe)\b",src):raise ValueError("unapproved proof declaration or placeholder")
    print(json.dumps({"classification":"LEAN_KERNEL_CHECKED_SCOPE_ONLY","source_sha256":sha256(src).hexdigest(),
                      "theorems":audit(log),"implementation_certified":False},sort_keys=True))
