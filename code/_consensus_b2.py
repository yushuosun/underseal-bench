#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 置信加权投票: 用 PP-OCRv6 rec_score (来自 _ppocrv6_redch_pred2) 在"全不同"时打破平局
import os, json, re
import numpy as np
from collections import defaultdict, Counter
def norm(t):
    if not t: return ""
    t=re.sub(r'\s+','',t)
    for ch,en in {"，":",","；":";","：":":","！":"!","？":"?","（":"(","）":")","【":"[","】":"]"," ":""}.items(): t=t.replace(ch,en)
    return t.strip()
def iou(b1,b2):
    x1=max(b1[0],b2[0]);y1=max(b1[1],b2[1]);x2=min(b1[2],b2[2]);y2=min(b1[3],b2[3])
    if x2<x1 or y2<y1: return 0.0
    inter=(x2-x1)*(y2-y1);a1=(b1[2]-b1[0])*(b1[3]-b1[1]);a2=(b2[2]-b2[0])*(b2[3]-b2[1])
    u=a1+a2-inter; return inter/u if u>0 else 0.0
boxes={}
def load_e2e(fn,key):
    for l in open(fn,encoding='utf-8'):
        if not l.strip(): continue
        r=json.loads(l)
        if r.get('category') in ('Picture','Table'): continue
        k=(os.path.splitext(r['page'])[0],tuple(r['bbox']))
        e=boxes.setdefault(k,{'gold':r['gold'],'under':bool(r.get('under_seal'))})
        m=bool(r.get('missed')); p='' if m else r.get('pred','')
        e[key+'_missed']=m; e[key+'_pred']=p; e[key+'_ok']=(not m) and (norm(p)==norm(r['gold']))
load_e2e("e2e_mineru_redch.jsonl","mineru"); load_e2e("e2e_dots_redch.jsonl","dots")
bypage=defaultdict(list)
for (page,bb),e in boxes.items(): bypage[page].append((bb,e))
for page,lst in bypage.items():
    pf=os.path.join("_ppocrv6_redch_pred2",page+".json"); pp=[]
    if os.path.exists(pf):
        j=json.load(open(pf,encoding='utf-8')); pp=[x for x in (j if isinstance(j,list) else []) if 'bbox' in x and len(x['bbox'])>=4]
    used=set()
    for bb,e in lst:
        best=0;bi=None
        for i,x in enumerate(pp):
            if i in used: continue
            v=iou(list(bb),x['bbox'])
            if v>best and v>=0.5: best=v;bi=i
        if bi is not None:
            used.add(bi); e['ppocr_pred']=pp[bi]['text']; e['ppocr_score']=float(pp[bi].get('score',1.0)); e['ppocr_missed']=False; e['ppocr_ok']=norm(pp[bi]['text'])==norm(e['gold'])
        else:
            e['ppocr_pred']='';e['ppocr_score']=0.0;e['ppocr_missed']=True;e['ppocr_ok']=False
U=[e for e in boxes.values() if e['under']]
def rate(f): return np.mean([1 if f(e) else 0 for e in U])
def detected(e):  # [(engine,pred,is_ppocr)]
    out=[]
    for k in ['mineru','dots','ppocr']:
        if not e[k+'_missed'] and e[k+'_pred']: out.append((k,norm(e[k+'_pred'])))
    return out
def maj_plain(e):
    ps=[p for k,p in detected(e)]
    if not ps: return False
    return Counter(ps).most_common(1)[0][0]==norm(e['gold'])
def vote_conf(e, tau):
    # ≥2一致取多数; 否则 ppocr近确定(score>=tau)且检到 取ppocr, 否则 mineru(强基线)
    ps=[p for k,p in detected(e)]
    if not ps: return False
    c=Counter(ps); top,n=c.most_common(1)[0]
    if n>=2: return top==norm(e['gold'])
    # 全不同(或仅1检到)
    if (not e['ppocr_missed']) and e['ppocr_score']>=tau:
        return norm(e['ppocr_pred'])==norm(e['gold'])
    if not e['mineru_missed']: return e['mineru_ok']
    # mineru漏检: 退dots再ppocr
    if not e['dots_missed']: return e['dots_ok']
    return e['ppocr_ok']
print(f"=== 置信加权投票 (章下 N={len(U)}, strict) ===")
print(f"基线: mineru_redch单 {rate(lambda e:e['mineru_ok']):.4f} | 现最佳单引擎 mineru_ours 0.742")
print(f"裸多数投票(prev): {rate(maj_plain):.4f}")
for tau in [0.90,0.95,0.98,0.99]:
    print(f"置信加权投票 τ={tau}: {rate(lambda e:vote_conf(e,tau)):.4f}")
print(f"oracle上界(任一对): {rate(lambda e:e['mineru_ok'] or e['dots_ok'] or e['ppocr_ok']):.4f}")
# ppocr score 分布(读对vs读错,看score判别力)
ok=[e['ppocr_score'] for e in U if not e['ppocr_missed'] and e['ppocr_ok']]
bad=[e['ppocr_score'] for e in U if not e['ppocr_missed'] and not e['ppocr_ok']]
print(f"PP-OCRv6 score: 读对均值 {np.mean(ok):.3f}(n{len(ok)}) vs 读错均值 {np.mean(bad):.3f}(n{len(bad)}) — 判别力")
