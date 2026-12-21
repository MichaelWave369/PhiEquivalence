"""Small closed typed map language with explicit finite/affine witnesses."""
from dataclasses import dataclass
from .objects import Obj, array,fields,make,matrix,rat,qstr,stringify_matrix
from .lin import inverse,matvec,matmul,eye
from .wire import ident

SCHEMA="phiequivalence.map.v1"

@dataclass(frozen=True)
class Domain:
    kind:str
    units:str
    shape:object
    @staticmethod
    def of(o):
        if o.kind=="finite_set":shape=o.value
        elif o.kind=="vector":shape=len(o.value)
        else:shape=None
        return Domain(o.kind,o.units,shape)
    def wire(self):
        return {"kind":self.kind,"units":self.units,"shape":self.shape}

def domain(d):
    a=fields(d,("kind","units","shape"));units=ident(a["units"])
    kind=a["kind"];s=a["shape"]
    if kind=="finite_set":s=make("finite_set",s,units=units).value
    elif kind=="vector":
        if type(s) is not int or not 1<=s<=12:raise ValueError("invalid vector dimension")
    else:
        if kind not in ("integer","rational","polynomial","matrix","graph","recurrence","observer") or s is not None:raise ValueError("unsupported endpoint")
    return Domain(kind,units,s)

@dataclass(frozen=True)
class Map:
    kind:str
    source:Domain
    target:Domain
    args:tuple
    total:bool
    def image(self,x):
        if self.kind=="table":
            if x not in self.source.shape:raise ValueError("outside finite domain")
            vals=dict(self.args)
            if x not in vals:raise ValueError("partial mapping undefined")
            return vals[x]
        if self.kind=="identity":
            if self.source.kind=="finite_set":
                if x not in self.source.shape:raise ValueError("outside finite domain")
                return x
            o=make(self.source.kind,x,units=self.source.units)
            if Domain.of(o)!=self.source:raise ValueError("domain shape")
            return o.wire()["value"]
        a,b=self.args
        x=tuple(rat(i) for i in array(x,self.source.shape,self.source.shape))
        return tuple(qstr(v+w) for v,w in zip(matvec(a,x),b))
    def inverse(self):
        if not self.total:raise ValueError("partial maps have no declared total inverse")
        if self.kind=="identity":return self
        if self.kind=="table":
            if len({b for _,b in self.args})!=len(self.args) or set(b for _,b in self.args)!=set(self.target.shape):
                raise ValueError("not a bijection")
            return Map("table",self.target,self.source,tuple(sorted((b,a) for a,b in self.args)),True)
        inv=inverse(self.args[0]);t=tuple(-x for x in matvec(inv,self.args[1]))
        return Map("affine",self.target,self.source,(inv,t),True)
    def witness(self):
        if self.source.kind=="finite_set":
            values=[self.image(x) for x in self.source.shape if self.kind=="identity" or x in dict(self.args)]
            inverse_available=self.total and len(set(values))==len(values) and set(values)==set(self.target.shape)
            return {"total":self.total,"injective_on_defined":len(values)==len(set(values)),"onto":set(values)==set(self.target.shape),"inverse_available":inverse_available}
        try:self.inverse()
        except ValueError:return {"total":self.total,"inverse_available":False}
        return {"total":self.total,"inverse_available":True}
    def wire(self):
        args=None if self.kind=="identity" else self.args if self.kind=="table" else {"matrix":stringify_matrix(self.args[0]),"offset":tuple(qstr(k) for k in self.args[1])}
        return {"schema":SCHEMA,"kind":self.kind,"source":self.source.wire(),"target":self.target.wire(),"args":args,"total":self.total}

def parse(d):
    q=fields(d,("schema","kind","source","target","args","total"))
    if q["schema"]!=SCHEMA or type(q["total"]) is not bool:raise ValueError("map schema")
    src,tgt,kind,a,total=domain(q["source"]),domain(q["target"]),q["kind"],q["args"],q["total"]
    if kind=="identity":
        if a is not None or src!=tgt or not total:raise ValueError("invalid identity")
        return Map(kind,src,tgt,(),total)
    if kind=="table":
        if src.kind!="finite_set" or tgt.kind!="finite_set":raise ValueError("table endpoints must be finite")
        out={}
        for row in array(a,64):
            l,r=array(row,2,2)
            if l not in src.shape or r not in tgt.shape or l in out:raise ValueError("invalid table row")
            out[l]=r
        if total and tuple(sorted(out))!=src.shape:raise ValueError("totality not witnessed")
        return Map(kind,src,tgt,tuple(sorted(out.items())),total)
    if kind=="affine":
        if src.kind!="vector" or tgt.kind!="vector" or not total:raise ValueError("affine endpoints and totality")
        v=fields(a,("matrix","offset"));m=matrix(v["matrix"]);b=tuple(rat(x) for x in array(v["offset"],tgt.shape,tgt.shape))
        if len(m)!=tgt.shape or len(m[0])!=src.shape:raise ValueError("affine dimension mismatch")
        return Map(kind,src,tgt,(m,b),total)
    raise ValueError("unsupported map primitive")

def linear_roots_cancel(numerator,denominator):
    """Factored monic linear factors over Q. Retain all original poles."""
    n=[rat(x) for x in array(numerator,32)];d=[rat(x) for x in array(denominator,32)]
    excluded=tuple(sorted(set(d)))
    for a in d.copy():
        if a in n:n.remove(a);d.remove(a)
    return {"numerator_roots":tuple(qstr(x) for x in sorted(n)),"denominator_roots":tuple(qstr(x) for x in sorted(d)),
            "excluded_points":tuple(qstr(x) for x in excluded),"scope":"Q minus original denominator roots"}

def verify_inverse(f,g):
    if f.source!=g.target or f.target!=g.source or not f.total or not g.total:return False
    if f.source.kind=="finite_set":
        return all(g.image(f.image(x))==x for x in f.source.shape) and all(f.image(g.image(y))==y for y in f.target.shape)
    if f.kind==g.kind=="identity":return True
    if f.kind==g.kind=="affine":
        a,b=f.args;c,d=g.args
        return matmul(c,a)==eye(f.source.shape) and matmul(a,c)==eye(f.target.shape) and all(not (x+y) for x,y in zip(matvec(c,b),d)) and all(not (x+y) for x,y in zip(matvec(a,d),b))
    return False
