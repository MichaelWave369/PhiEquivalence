"""Exact objects with separate semantic and provenance commitments."""
from fractions import Fraction
from dataclasses import dataclass
import re
from .wire import canonical,digest,ident,loads,validate

OBJECT="phiequivalence.object.v1"
TYPES=frozenset({"integer","rational","finite_set","vector","matrix","polynomial","graph","recurrence","observer"})
MAX_MATRIX=12

def fields(d,expected):
    if type(d) is not dict or set(d)!=set(expected):raise ValueError("unexpected or missing fields")
    return d

def array(value,n,lo=0):
    if type(value) not in (list,tuple) or not lo<=len(value)<=n:raise ValueError("dimension outside supported scope")
    return value

def rat(x):
    if type(x) is int:
        if x.bit_length()>384:raise ValueError("scalar exceeds bound")
        return Fraction(x)
    if type(x) is not str or not re.fullmatch(r"-?(?:0|[1-9][0-9]{0,79})(?:/[1-9][0-9]{0,79})?",x) or x=="-0" or x.startswith("-0/"):
        raise ValueError("invalid exact rational")
    return Fraction(x)

def qstr(x):
    f=Fraction(x)
    if max(f.numerator.bit_length(),f.denominator.bit_length())>384:raise ValueError("arithmetic resource bound")
    return str(f)

def matrix(x):
    rows=tuple(tuple(rat(a) for a in array(r,MAX_MATRIX,1)) for r in array(x,MAX_MATRIX,1))
    if len({len(r) for r in rows})!=1:raise ValueError("ragged matrix")
    return rows

def stringify_matrix(a):
    return tuple(tuple(qstr(x) for x in row) for row in a)

def _indexed(x,kind):
    ids=tuple(ident(t) for t in array(x,64))
    if len(set(ids))!=len(ids):raise ValueError(f"duplicate {kind}")
    return ids

def normalize(kind,x):
    if kind=="integer":
        if type(x) is not int:raise ValueError("integer domain requires integer wire value")
        return rat(x).numerator
    if kind=="rational":return qstr(rat(x))
    if kind=="finite_set":return tuple(sorted(_indexed(x,"set label")))
    if kind=="vector":return tuple(qstr(rat(a)) for a in array(x,MAX_MATRIX,1))
    if kind=="matrix":return stringify_matrix(matrix(x))
    if kind=="polynomial":
        p=fields(x,("variables","terms"))
        vs=_indexed(p["variables"],"variable")
        if len(vs)>6:raise ValueError("polynomial variable cap")
        terms={}
        for a in array(p["terms"],128):
            e,c=array(a,2,2);power=tuple(array(e,len(vs),len(vs)))
            if any(type(i) is not int or not 0<=i<=16 for i in power) or sum(power)>24:raise ValueError("polynomial degree cap")
            terms[power]=terms.get(power,Fraction())+rat(c)
        return (vs,tuple((k,qstr(v)) for k,v in sorted(terms.items()) if v))
    if kind=="graph":
        g=fields(x,("vertices","edges","directed"))
        vs=tuple(sorted(_indexed(g["vertices"],"vertex")))
        dr=g["directed"]
        if type(dr) is not bool or len(vs)>12:raise ValueError("graph signature bound")
        es=[]
        for e in array(g["edges"],132):
            a,b=array(e,2,2)
            if a not in vs or b not in vs or a==b:raise ValueError("wrong graph endpoint or unsupported loop")
            es.append((a,b) if dr else tuple(sorted((a,b))))
        if len(es)!=len(set(es)):raise ValueError("parallel edges unsupported")
        return (vs,tuple(sorted(es)),dr)
    if kind=="recurrence":
        a=fields(x,("index","state","label"))
        i=a["index"]
        if type(i) is not int or abs(i)>10000:raise ValueError("index bound")
        return (i,tuple(qstr(rat(v)) for v in array(a["state"],12,1)),ident(a["label"]))
    if kind=="observer":return _indexed(x,"observer")
    raise ValueError("unsupported object kind")

def unwrap(kind,value):
    if kind=="polynomial":return {"variables":value[0],"terms":value[1]}
    if kind=="graph":return {"vertices":value[0],"edges":value[1],"directed":value[2]}
    if kind=="recurrence":return {"index":value[0],"state":value[1],"label":value[2]}
    return value

@dataclass(frozen=True)
class Obj:
    identity:str
    source:str
    kind:str
    units:str
    value:object
    @property
    def domain(self):return self.kind,self.units
    @property
    def semantic_digest(self):return digest({"kind":self.kind,"units":self.units,"value":unwrap(self.kind,self.value)})
    @property
    def artifact_digest(self):return digest(self.wire())
    def wire(self):
        return {"schema":OBJECT,"id":self.identity,"source":self.source,"kind":self.kind,"units":self.units,"value":unwrap(self.kind,self.value)}
    def same_value(self,other):
        return self.domain==other.domain and self.value==other.value
    def cast_q(self):
        if self.kind!="integer":raise ValueError("only explicit integer to rational cast")
        return make("rational",qstr(self.value),identity=self.identity,source=self.source,units=self.units)

def parse(x):
    validate(x)
    o=fields(x,("schema","id","source","kind","units","value"))
    if o["schema"]!=OBJECT or not isinstance(o["kind"],str) or o["kind"] not in TYPES:raise ValueError("object schema or domain")
    return Obj(ident(o["id"]),ident(o["source"]),o["kind"],ident(o["units"]),normalize(o["kind"],o["value"]))

def make(kind,value,*,identity="fixture",source="local",units="unitless"):
    return parse({"schema":OBJECT,"id":identity,"kind":kind,"units":units,"source":source,"value":value})

def read(data):return parse(loads(data))
def encode(obj):return canonical(obj.wire())
