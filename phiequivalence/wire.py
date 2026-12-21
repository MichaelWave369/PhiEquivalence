"""Strict JSON envelope and reproducible integrity digests."""
import hashlib
import json
import re

MAX_BYTES=256*1024
MAX_DEPTH=24
MAX_ITEMS=8192

def _pairs(seq):
    out={}
    for k,v in seq:
        if k in out: raise ValueError("duplicate JSON key")
        out[k]=v
    return out

def _no(_):
    raise ValueError("non-exact number or nonstandard JSON value")

def _integer(s):
    if len(s)>128 or s=="-0":
        raise ValueError("noncanonical integer or exceeds digit bound")
    return int(s)

def validate(x,limit=MAX_ITEMS):
    stack=[(x,0)]
    count=0
    while stack:
        a,d=stack.pop();count+=1
        if count>limit or d>MAX_DEPTH:raise ValueError("JSON structure exceeds bound")
        if type(a) is str:
            if len(a)>4096:raise ValueError("string too long")
            a.encode("utf-8","strict")
        elif type(a) is int:
            if a.bit_length()>512:raise ValueError("integer exceeds bound")
        elif type(a) in (bool,type(None)):pass
        elif type(a) is dict:
            if any(type(k) is not str for k in a):raise ValueError("nonstring key")
            stack.extend((k,d+1) for k in a)
            stack.extend((v,d+1) for v in a.values())
        elif type(a) in (list,tuple):
            stack.extend((v,d+1) for v in a)
        else:raise ValueError("unsupported wire type")
    return x

def loads(data):
    if not isinstance(data,bytes) or len(data)>MAX_BYTES:raise ValueError("request byte limit")
    try:
        return validate(json.loads(data.decode("utf-8"),object_pairs_hook=_pairs,
           parse_float=_no,parse_int=_integer,parse_constant=_no))
    except (RecursionError,UnicodeError) as e:raise ValueError("invalid or excessively nested input") from e

def canonical(x):
    validate(x)
    raw=json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()
    if len(raw)>MAX_BYTES:raise ValueError("canonical byte bound")
    return raw

def digest(x):
    return hashlib.sha256(canonical(x)).hexdigest()

def ident(s):
    if not isinstance(s,str) or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.:-]{0,95}",s):
        raise ValueError("invalid identifier")
    return s
