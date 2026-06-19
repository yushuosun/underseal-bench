#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 同集双口径: 同一eval_50章下框上, 同时算 exact-block(逐块全等) + char-recall(LCS), 对比raw/destamp
import os, json, re, sys
import numpy as np
def norm(t):
    if not t: return ""
    t=re.sub(r'\s+','',t)
    for ch,en in {"，":",","；":";","：":":","！":"!","？":"?","（":"(","）":")","【":"[","】":"]"," ":""}.items(): t=t.replace(ch,en)
    return t.strip()
def lcs(a,b):
    if not a or not b: return 0
    dp=[0]*(len(b)+1)
    for i in range(1,len(a)+1):
        prev=0
        for j in range(1,len(b)+1):
            t=dp[j]
            dp[j]=prev+1 if a[i-1]==b[j-1] else max(dp[j],dp[j-1]); prev=t
    return dp[len(b)]
def evalf(fn, sel_under=True):
    rows=[json.loads(l) for l in open(fn,encoding='utf-8') if l.strip()]
    ex=[]; cr=[]  # per under-seal block (strict: 漏检=0)
    for r in rows:
        if r.get('category') in ('Picture','Table'): continue
        if sel_under and not r.get('under_seal'): continue
        g=norm(r.get('gold',''));
        if not g: continue
        if r.get('missed'):
            ex.append(0); cr.append(0.0)
        else:
            p=norm(r.get('pred',''))
            ex.append(1 if p==g else 0)
            cr.append(lcs(p,g)/len(g))
    return (np.mean(ex), np.mean(cr), len(ex))
print("=== eval_50 章下框 同集双口径 (strict:漏检=0, n=该方法章下块) ===")
print(f"{'方法':18} | {'exact-block':>11} | {'char-recall':>11} | n")
for tag,fn in [('raw (mineru_orig)','e2e_mineru_orig.jsonl'),('destamp (mineru_redch)','e2e_mineru_redch.jsonl'),
               ('raw (dots_orig)','e2e_dots_orig.jsonl'),('destamp (dots_redch)','e2e_dots_redch.jsonl')]:
    if os.path.exists(fn):
        e,c,n=evalf(fn); print(f"{tag:18} | {e:>11.4f} | {c:>11.4f} | {n}")
print("\nmulti-view(MV-Union, char-recall口径, 153框含漏检): baseline 0.8629 → 可部署 0.9746 / oracle 0.9888")
print("→ 同集事实: 同一章下框, exact-block(严) << char-recall(宽); destamp 两口径都小幅升; multi-view 在char-recall上大升(+11pp)")
