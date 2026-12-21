import argparse
from pathlib import Path
import sys
from . import VERSION
from .certificates import issue
from .relations import evaluate,RELATIONS
from .reconstruction import solve
from .maps import parse as mapping
from .composition import Path as MapPath,commutes
from .objects import parse as obj
from .invariants import agreement
from .observation import partition
from .verify import verify
from .wire import MAX_BYTES,canonical,loads

def read(path):
    with Path(path).open("rb") as f:return loads(f.read(MAX_BYTES+1))

def run(command,data):
    if command in ("compare","counterexample"):return evaluate(data)
    if command=="certify":return issue(data)
    if command in ("verify","replay"):return verify(data)
    if command=="transform":
        from .objects import fields
        q=fields(data,("map","value"));m=mapping(q["map"])
        return {"value":m.image(q["value"]),"witness":m.witness(),"scope":"declared map","authority":"none"}
    if command=="invariant":
        from .objects import fields
        q=fields(data,("source","target","names"))
        return {"findings":agreement(obj(q["source"]),obj(q["target"]),q["names"]),"authority":"none"}
    if command=="reconstruct":
        from .objects import fields
        q=fields(data,("matrix","observed"))
        return {**solve(q["matrix"],q["observed"]),"authority":"none"}
    if command=="compose":
        from .objects import fields,array
        q=fields(data,("left","right"));p=lambda k:MapPath(tuple(mapping(x) for x in array(q[k],12,1)))
        return {**commutes(p("left"),p("right")),"authority":"none"}
    if command=="partition":
        from .objects import fields,array
        q=fields(data,("objects","observers"))
        return {**partition(tuple(obj(x) for x in array(q["objects"],64,1)),q["observers"]),"authority":"none"}
    raise ValueError("command unavailable")

def invoke(args=None):
    p=argparse.ArgumentParser(prog="phiequivalence")
    p.add_argument("command",choices=["capabilities","compare","transform","invariant","reconstruct","compose","partition","certify","verify","replay","counterexample","benchmark"])
    p.add_argument("input",nargs="?")
    p.add_argument("--out")
    a=p.parse_args(args)
    result_code=0
    try:
        if a.command=="capabilities":r={"schema":"phiequivalence.capabilities.v1","reference":VERSION,"relationships":RELATIONS,"authority":"none","runtime":"offline","checks":"bounded exact"}
        elif a.command=="benchmark":
            from .experiments import report
            r=report()
        else:
            if a.input is None:raise ValueError("provide one explicit local input path")
            r=run(a.command,read(a.input))
            if r.get("verification") in ("REJECTED","UNAVAILABLE") or r.get("verdict")=="INVALID_REQUEST":result_code=2
        data=canonical(r)+b"\n"
        if a.out:
            with Path(a.out).open("xb") as f:f.write(data)
        else:sys.stdout.buffer.write(data)
    except (ValueError,TypeError,KeyError,ImportError,OSError) as e:
        print(f"REFUSED: {e}",file=sys.stderr)
        return 2
    return result_code

if __name__=="__main__":sys.exit(invoke())
