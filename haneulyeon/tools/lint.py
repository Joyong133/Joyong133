#!/usr/bin/env python3
"""Finds one-line blocks in GDScript that do something other than they look like.

    if a: if b: x()
    elif c: y()          # belongs to the inner "if b", never runs when a is false

Such a line once kept the controllers from being read in every build. build.sh stops when one is found.
With -v also lists statements that follow a one-line "if", "for" or "while" on the same line (they belong to it).
"""
import re, glob, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'game') + '/'
KW=re.compile(r'(if|elif|else|for|while|match)\b')
def body(t):
    d=0; q=None; i=0
    while i<len(t):
        c=t[i]
        if q:
            if c=='\\': i+=1
            elif c==q: q=None
        elif c in '"\'': q=c
        elif c=='#': return None
        elif c in '([{': d+=1
        elif c in ')]}': d-=1
        elif c==':' and d==0 and t[i:i+2]!=':=': return t[i+1:].strip()
        i+=1
    return None
def stmts(b):
    out=[];d=0;q=None;s='';i=0
    while i<len(b):
        c=b[i]
        if q:
            s+=c
            if c=='\\' and i+1<len(b): i+=1; s+=b[i]
            elif c==q: q=None
            i+=1; continue
        if c in '"\'': q=c
        elif c=='#': break
        elif c in '([{': d+=1
        elif c in ')]}': d-=1
        if c==';' and d==0: out.append(s.strip()); s=''
        else: s+=c
        i+=1
    out.append(s.strip()); return [x for x in out if x]
bad=0
for p in sorted(glob.glob(ROOT+'**/*.gd',recursive=True)):
    if '/addons/' in p or '/android/' in p: continue
    L=open(p,encoding='utf-8').read().split('\n')
    for i,x in enumerate(L):
        t=x.lstrip('\t'); ind=len(x)-len(t)
        if KW.match(t):
            b=body(t)
            if b and any(re.match(r'(if|for|while)\b',s) for s in stmts(b)):
                j=i+1
                while j<len(L) and (L[j].strip()=='' or L[j].strip().startswith('#')): j+=1
                if j<len(L):
                    y=L[j].lstrip('\t')
                    if len(L[j])-len(y)==ind and re.match(r'(elif|else)\b',y): bad+=1; print(f'{p[len(ROOT):]}:{i+1}: the next line belongs to the inner block: {t[:150]}  ->  {y[:80]}')
        if '-v' not in sys.argv: continue
        st=stmts(t)
        for k,s in enumerate(st[:-1]):
            if k>0 and re.match(r'(if|for|while)\b.*:',re.sub(r'"[^"]*"','""',s)): print('follows  ',p[len(ROOT):],i+1,' ; '.join(st[max(k-1,0):k+3])[:170]); break
sys.exit(1 if bad else 0)
