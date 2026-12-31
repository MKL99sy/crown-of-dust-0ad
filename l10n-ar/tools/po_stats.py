#!/usr/bin/env python3
import sys, glob
sys.path.insert(0, __file__.rsplit("/",1)[0])
from po_lib import parse
for path in sys.argv[1:]:
    for p in sorted(glob.glob(path)):
        t,tr,f,un=parse(p)
        print(f"{p}: total={t} translated={tr} ({100.0*tr/t if t else 0:.1f}%) fuzzy={f} untranslated={len(un)}")
