import argparse
import sys
from .wire import canonical
from . import VERSION

def invoke(args=None):
    p=argparse.ArgumentParser(prog="phiequivalence")
    p.add_argument("command",choices=["capabilities"])
    p.parse_args(args)
    print(canonical({"schema":"phiequivalence.capabilities.v1","reference":VERSION,"supported":["strict-json","canonical-digest"],"authority":"none","runtime":"offline"}).decode())
    return 0

if __name__=="__main__":
    sys.exit(invoke())
