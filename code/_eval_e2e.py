#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 从 e2e_*.jsonl(每GT块一行,带 missed/pred/gold/under_seal)算 检测召回/headline/strict(全体+章下),与PP-OCRv6同口径
import sys, os, json, re, glob
import numpy as np
def norm(t):
    if not t: return ""
    t=re.sub(r'\s+','',t)
    for ch,en in {"，":",","；":";","：":":","！":"!","？":"?","（":"(","）":")","【":"[","】":"]"," ":""}.items():
        t=t.replace(ch,en)
    return t.strip()
def evalf(fn):
    rows=[json.loads(l) for l in open(fn,encoding='utf-8') if l.strip()]
    bypage={}
    for r in rows:
        if r.get('category') in ('Picture','Table'): continue
        bypage.setdefault(os.path.splitext(r['page'])[0],[]).append(r)
    def rep(sel):
        recs=[]; heads=[]; stricts=[]; M=T=C=0
        for stem,rs in bypage.items():
            f=[r for r in rs if sel(r.get('under_seal'))]
            if not f: continue
            matched=[r for r in f if not r.get('missed')]
            corr=[1 if norm(r.get('pred',''))==norm(r.get('gold','')) else 0 for r in matched]
            allc=[(0 if r.get('missed') else (1 if norm(r.get('pred',''))==norm(r.get('gold','')) else 0)) for r in f]
            T+=len(f); M+=len(matched); C+=sum(allc)
            recs.append(len(matched)/len(f))
            if corr: heads.append(np.mean(corr))
            stricts.append(np.mean(allc))
        return (M/T if T else 0, np.mean(heads) if heads else 0, np.mean(stricts) if stricts else 0, M, T)
    return rep
print(f"{'方法':28} | {'章下召回':>8} {'章下head':>8} {'章下strict':>9} | {'全体head':>8} {'全体strict':>9}")
print("-"*92)
for fn in sorted(sys.argv[1:]):
    rep=evalf(fn)
    ua=rep(lambda u:True); us=rep(lambda u:u)
    name=os.path.basename(fn).replace('e2e_','').replace('.jsonl','')
    print(f"{name:28} | {us[0]:>8.3f} {us[1]:>8.4f} {us[2]:>9.4f} | {ua[1]:>8.4f} {ua[2]:>9.4f}")
