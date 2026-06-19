#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# MV-Union召回分析: 每章下框各视图char-recall + union(取最优/一致). 对比单视图baseline 0.9799.
import sys,json,re
from difflib import SequenceMatcher
from collections import defaultdict
def norm(t):
    if not t:return ''
    t=re.sub(r'\s+','',t)
    for a,b in {'，':',','；':';','：':':','（':'(','）':')'}.items():t=t.replace(a,b)
    return t
def cr(pred,gold):
    g=norm(gold); p=norm(pred)
    if not g:return None
    return sum(b.size for b in SequenceMatcher(None,p,g).get_matching_blocks())/len(g)
rows=[json.loads(l) for l in open(sys.argv[1],encoding='utf-8')]
bybox=defaultdict(dict)
for r in rows:
    c=cr(r['pred'],r['gold'])
    if c is not None: bybox[(r['stem'],r['box'])][r['tag']]=(c,r['gold'],r['pred'])
# 各视图 + union(取各视图最优=oracle上界) 的 char-recall(按字加权)
def agg(selector):
    tl=tot=0
    for k,views in bybox.items():
        if not views:continue
        c,g,p=selector(views)
        tl+=c*len(norm(g)); tot+=len(norm(g))
    return tl/max(1,tot)
import statistics
print(f'章下框数(有gold): {len(bybox)}')
for tag in ['line','ctx']:
    items=[(v[tag][0],len(norm(v[tag][1]))) for v in bybox.values() if tag in v]
    cw=sum(c*l for c,l in items)/max(1,sum(l for c,l in items))
    print(f'  视图[{tag}]: char-recall {cw:.4f} (n={len(items)})')
# union: 每框取最高char-recall的视图(oracle上界)
print(f'  ★union(取最优视图,oracle上界): {agg(lambda v: max(v.values(),key=lambda x:x[0])):.4f}')
print(f'  (单视图whole-page baseline: 0.9799)')
