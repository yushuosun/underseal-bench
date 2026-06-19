#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 跨引擎一致性拦B类误读: MinerU_redch + dots_redch(两doc-VLM) + PP-OCRv6_redch(去相关) 逐章下框对齐
import os, json, re
import numpy as np
from collections import defaultdict, Counter
def norm(t):
    if not t: return ""
    t=re.sub(r'\s+','',t)
    for ch,en in {"，":",","；":";","：":":","！":"!","？":"?","（":"(","）":")","【":"[","】":"]"," ":""}.items():
        t=t.replace(ch,en)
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
        k=(os.path.splitext(r['page'])[0], tuple(r['bbox']))
        e=boxes.setdefault(k,{'gold':r['gold'],'under':bool(r.get('under_seal'))})
        missed=bool(r.get('missed')); pred='' if missed else r.get('pred','')
        e[key+'_missed']=missed; e[key+'_pred']=pred
        e[key+'_ok']=(not missed) and (norm(pred)==norm(r['gold']))
load_e2e("e2e_mineru_redch.jsonl","mineru")
load_e2e("e2e_dots_redch.jsonl","dots")
# PP-OCRv6 redch pagedir → match to GT bboxes
bypage=defaultdict(list)
for (page,bb),e in boxes.items(): bypage[page].append((bb,e))
for page,lst in bypage.items():
    pf=os.path.join("_ppocrv6_redch_pred",page+".json"); pp=[]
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
            used.add(bi); e['ppocr_pred']=pp[bi]['text']; e['ppocr_missed']=False; e['ppocr_ok']=norm(pp[bi]['text'])==norm(e['gold'])
        else:
            e['ppocr_pred']='';e['ppocr_missed']=True;e['ppocr_ok']=False
U=[e for e in boxes.values() if e['under']]
def rate(f): return np.mean([1 if f(e) else 0 for e in U])
print(f"=== 章下框 N={len(U)} (strict口径: 漏检或读错=0) ===")
print(f"单引擎 strict: mineru_redch {rate(lambda e:e['mineru_ok']):.4f} | dots_redch {rate(lambda e:e['dots_ok']):.4f} | PP-OCRv6_redch {rate(lambda e:e['ppocr_ok']):.4f}")
print(f"--- 并集(oracle, 任一引擎对=对, 含跨引擎补漏检) ---")
print(f"  mineru∪PP-OCRv6      {rate(lambda e:e['mineru_ok'] or e['ppocr_ok']):.4f}")
print(f"  mineru∪dots          {rate(lambda e:e['mineru_ok'] or e['dots_ok']):.4f}")
print(f"  mineru∪dots∪PP-OCRv6  {rate(lambda e:e['mineru_ok'] or e['dots_ok'] or e['ppocr_ok']):.4f}")
def maj(e):
    ps=[norm(e[k+'_pred']) for k in ['mineru','dots','ppocr'] if not e[k+'_missed'] and e[k+'_pred']]
    if not ps: return False
    return Counter(ps).most_common(1)[0][0]==norm(e['gold'])
print(f"--- 可部署(无GT) ---")
print(f"  3引擎多数投票 strict  {rate(maj):.4f}")
# B类拦截分析
mwrong=[e for e in U if not e['mineru_ok']]
print(f"\n=== B类拦截分析 ===")
print(f"mineru_redch 章下错/漏 {len(mwrong)}/{len(U)}; 其中 PP-OCRv6 读对(去相关救回) {sum(e['ppocr_ok'] for e in mwrong)} | dots读对 {sum(e['dots_ok'] for e in mwrong)}")
bothvlm=[e for e in U if not e['mineru_ok'] and not e['dots_ok']]
print(f"MinerU&dots两VLM都错/漏 {len(bothvlm)}(最难B类); PP-OCRv6 读对 {sum(e['ppocr_ok'] for e in bothvlm)}")
# 分歧flag精度: mineru vs ppocr 都检到但读不同 → mineru真错率
dis=[e for e in U if not e['mineru_missed'] and not e['ppocr_missed'] and norm(e['mineru_pred'])!=norm(e['ppocr_pred'])]
print(f"mineru/PP-OCRv6 都检到但读分歧 {len(dis)}; 其中 mineru 真错 {sum(not e['mineru_ok'] for e in dis)} (分歧→flag精度 {np.mean([not e['mineru_ok'] for e in dis]) if dis else 0:.2f})")
# 打印PP-OCRv6救回mineru的具体例子
print(f"\n=== PP-OCRv6 救回 mineru 的例子(去相关价值)===")
n=0
for e in mwrong:
    if e['ppocr_ok']:
        print(f"  gold='{e['gold'][:24]}' mineru='{e['mineru_pred'][:24]}'(missed={e['mineru_missed']}) ppocr='{e['ppocr_pred'][:24]}'✓")
        n+=1
        if n>=12: break
