"""A bounded typed path; no implication from a weak edge to strong equivalence."""
from dataclasses import dataclass
from fractions import Fraction as Q
from .maps import Map
from .lin import eye
from .objects import array,qstr

@dataclass(frozen=True)
class Path:
    steps:tuple[Map,...]
    def __post_init__(self):
        if type(self.steps) is not tuple or not 1<=len(self.steps)<=12 or any(not isinstance(m,Map) for m in self.steps):
            raise ValueError("typed primitive path, at most 12 edges")
        if any(a.target!=b.source for a,b in zip(self.steps,self.steps[1:])):
            raise ValueError("intermediate dimensions, units or domains differ")
    @property
    def source(self):return self.steps[0].source
    @property
    def target(self):return self.steps[-1].target
    def image(self,value):
        for m in self.steps:value=m.image(value)
        return value
    def compose(self,following):
        if not isinstance(following,Path):raise ValueError("typed following path")
        return Path(self.steps+following.steps)
    def report(self):
        covered=True
        if self.source.kind=="finite_set":
            for a in self.source.shape:
                try:self.image(a)
                except ValueError:covered=False
        else:covered=all(x.total for x in self.steps)
        losses=tuple(i for i,x in enumerate(self.steps) if not x.witness().get("inverse_available"))
        return {"direction":"input_to_output","total_on_declared_source":covered,"invertibility_not_established_edges":losses,
                "proof_inheritance":False,"loss_not_assumed_repaired":bool(losses)}
def _finite_image(path,x):
    try:return (True,path.image(x))
    except ValueError:return (False,None)

def commutes(a,b):
    if a.source!=b.source or a.target!=b.target:raise ValueError("diagram endpoint mismatch")
    if a.source.kind=="finite_set":
        for x in a.source.shape:
            y=_finite_image(a,x);z=_finite_image(b,x)
            if y!=z:return {"commutes":False,"counterexample":x,"left":y,"right":z,"method":"exact_definedness_and_image"}
        return {"commutes":True,"method":"exhaustive_finite_definedness_and_image"}
    if a.source.kind=="vector":
        n=a.source.shape
        # Affine map equality follows from origin and every basis point.
        samples=[tuple(Q() for _ in range(n)),*eye(n)]
        for x in samples:
            p=tuple(map(qstr,x));y=a.image(p);z=b.image(p)
            if y!=z:return {"commutes":False,"counterexample":p,"left":y,"right":z,"method":"affine_origin_and_basis"}
        return {"commutes":True,"method":"affine_origin_and_basis"}
    if all(x.kind=="identity" for x in (*a.steps,*b.steps)):
        return {"commutes":True,"method":"typed_identity"}
    return {"commutes":None,"method":"unverified_scope"}
