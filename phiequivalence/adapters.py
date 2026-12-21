"""Narrow typed offline adapters; no remote calls or execution."""
import keyword
import re
from .objects import Obj,rat,make
from .wire import digest

PHILEMMA_REV="548a55cd24540b4b7741bd5e245c0e9b9923367d"
def _expression(p):
    vs,ts=p.value
    if any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,30}",v) or keyword.iskeyword(v) for v in vs):
        raise ValueError("variable unsupported by target finite polynomial fragment")
    pieces=[]
    if len(ts)>24:raise ValueError("target expression size")
    for powers,c in ts:
        f=rat(c)
        coef=f"({f.numerator})" if f.denominator==1 else f"(({f.numerator})/{f.denominator})"
        words=[coef]+[(v if pwr==1 else f"({v}**{pwr})") for v,pwr in zip(vs,powers) if pwr]
        pieces.append("("+"*".join(words)+")")
    out="+".join(pieces) or "0"
    if len(out)>1200:raise ValueError("target expression length")
    return out

def export_polynomial(left,right):
    if not isinstance(left,Obj) or not isinstance(right,Obj) or left.domain!=("polynomial","unitless") or left.domain!=right.domain or left.value[0]!=right.value[0]:
        raise ValueError("unconditional unitless Q-polynomials over identical ordered variables only")
    if not left.value[0]:raise ValueError("target variable declaration required")
    body={"schema":"philemma.source.v1","module":"PhiEquivalence","variables":list(left.value[0]),
          "lemmas":[{"id":"exact_fragment","assumptions":[],"claim":[_expression(left),_expression(right)],"depends_on":[]}]}
    return {"schema":"phiequivalence.adapter.v1","provider":"PhiLemma","revision":PHILEMMA_REV,"authority":"none",
            "status":"PREVIEW_DATA_ONLY","source_sha256":digest(body),"source":body}

def fixture_polynomial(equal=True):
    def f(c):return make("polynomial",{"variables":["x"],"terms":[[[2],"1"],[[1],"2"],[[0],c]]})
    return export_polynomial(f("1"),f("1" if equal else "2"))
