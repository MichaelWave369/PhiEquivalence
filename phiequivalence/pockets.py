"""Bounded finite assignment gluing, with a separate dependency graph."""
from dataclasses import dataclass
from .wire import digest,ident
from .objects import array,rat,qstr

MAX=128
DEPTH=24

@dataclass(frozen=True)
class Pocket:
    identity:str
    parent:str|None
    bindings:tuple
    dependencies:tuple[str,...]=()
    def __post_init__(self):
        ident(self.identity)
        if self.parent is not None:ident(self.parent)
        if type(self.bindings) is not tuple or type(self.dependencies) is not tuple:raise ValueError("immutable pocket fields")
        a=[(ident(k),qstr(rat(v))) for k,v in array(self.bindings,64)]
        if len({k for k,v in a})!=len(a):raise ValueError("duplicate local coordinate")
        for d in array(self.dependencies,32):ident(d)
        if len(set(self.dependencies))!=len(self.dependencies):raise ValueError("duplicate dependency")
        object.__setattr__(self,"bindings",tuple(sorted(a)))
        object.__setattr__(self,"dependencies",tuple(sorted(self.dependencies)))

def combine(rows):
    table={};conflicts=[]
    for origin,items in rows:
        for k,v in items:
            if k in table and table[k][1]!=v:
                old,w=table[k]
                conflicts.append((k,old,w,origin,v))
            else:table.setdefault(k,(origin,v))
    return {"status":"CONFLICT" if conflicts else "UNIQUE_ON_UNION","conflicts":tuple(sorted(set(conflicts))),
            "assignments":tuple((k,v) for k,(_,v) in sorted(table.items())) if not conflicts else ()}

class Mesh:
    def __init__(self,pockets):
        a=tuple(array(pockets,MAX,1))
        if any(not isinstance(x,Pocket) for x in a):raise ValueError("typed pockets only")
        self._nodes={x.identity:x for x in a}
        if len(self._nodes)!=len(a):raise ValueError("duplicate pocket")
        self._contain={x.identity:[] for x in a}
        self._parents={}
        self._cache={}
        for p in a:
            if p.parent is not None:
                if p.parent not in self._nodes:raise ValueError("missing container")
                self._contain[p.parent].append(p.identity)
            if any(x not in self._nodes for x in p.dependencies):raise ValueError("missing dependency")
        for k in self._nodes:
            trail=[];p=k
            while p is not None:
                if p in trail or len(trail)>=DEPTH:raise ValueError("containment cycle or depth bound")
                trail.append(p);p=self._nodes[p].parent
            self._parents[k]=tuple(trail)
        for k in self._nodes:self.scope(k)

    def route(self,left,right):
        if left not in self._parents or right not in self._parents:raise ValueError("unknown scope")
        a,b=self._parents[left],self._parents[right]
        if left==right:return "STAY"
        if left in b:return "INWARD"
        if right in a:return "OUTWARD"
        return "LATERAL" if set(a)&set(b) else "CROSS_ROOT_REVIEW"

    def lca(self,a,b):
        if a not in self._parents or b not in self._parents:raise ValueError("unknown scope")
        return next((k for k in self._parents[a] if k in self._parents[b]),None)

    def scope(self,root,budget=2048):
        if root not in self._nodes or type(budget) is not int or not 1<=budget<=8192:raise ValueError("scope or budget")
        visited=set();stack=set();count=0;height={}
        def visit(k,d):
            nonlocal count
            count+=1
            if count>budget or d>DEPTH:raise ValueError("scope depth or work bound")
            if k in stack:raise ValueError("dependency cycle")
            if k in visited:
                if d+height[k]>DEPTH:raise ValueError("scope depth cap")
                return height[k]
            stack.add(k)
            heights=[visit(n,d+1) for n in sorted(set(self._contain[k])|set(self._nodes[k].dependencies))]
            stack.remove(k);visited.add(k)
            height[k]=max(heights,default=-1)+1
            return height[k]
        visit(root,0)
        return tuple(sorted(visited)),count

    def compare(self,root,budget=2048,*,use_cache=True):
        ids,work=self.scope(root,budget)
        footprint=tuple((k,self._nodes[k].parent,self._nodes[k].bindings,self._nodes[k].dependencies) for k in ids)
        pin=digest(footprint)
        hit=use_cache and root in self._cache and self._cache[root][0]==pin
        z=self._cache[root][1] if hit else combine((k,self._nodes[k].bindings) for k in ids)
        if use_cache:self._cache[root]=(pin,z)
        return {"scope":ids,"scope_sha256":pin,"result":dict(z),"visited_edges_inclusive":work,
                "gluing_bindings_evaluated":0 if hit else sum(len(self._nodes[k].bindings) for k in ids),"cache_hit":hit}

    def update(self,k,bindings):
        if k not in self._nodes:raise ValueError("unknown pocket")
        now=self._nodes[k]
        p=Pocket(k,now.parent,bindings,now.dependencies)
        affected=tuple(sorted(root for root in self._nodes if k in self.scope(root)[0]))
        self._nodes[k]=p
        for root in affected:self._cache.pop(root,None)
        return affected
