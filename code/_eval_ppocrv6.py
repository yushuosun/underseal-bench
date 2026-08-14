#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 端到端 pagedir 评测 + 显式检测召回 + 两口径(headline匹配/strict漏检=错)
# 用法: python _eval_ppocrv6.py <pagedir>
import sys, os, json, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import require_path
GT = require_path("UNDERSEAL_EVAL50_GT", "eval_50 ground-truth jsonl")
def norm(t):
    if not t: return ""
    t = re.sub(r'\s+', '', t)
    for ch, en in {"，":",","；":";","：":":","！":"!","？":"?","（":"(","）":")","【":"[","】":"]"," ":""}.items():
        t = t.replace(ch, en)
    return t.strip()
def iou(b1, b2):
    x1=max(b1[0],b2[0]);y1=max(b1[1],b2[1]);x2=min(b1[2],b2[2]);y2=min(b1[3],b2[3])
    if x2<x1 or y2<y1: return 0.0
    inter=(x2-x1)*(y2-y1); a1=(b1[2]-b1[0])*(b1[3]-b1[1]); a2=(b2[2]-b2[0])*(b2[3]-b2[1])
    u=a1+a2-inter; return inter/u if u>0 else 0.0
def match(ocr, std, th=0.5):
    used=set(); res={}
    for j,s in enumerate(std):
        best=0; bi=None
        for i,o in enumerate(ocr):
            if i in used: continue
            v=iou(o['bbox'], s['bbox'])
            if v>best and v>=th: best=v; bi=i
        if bi is not None: res[j]=bi; used.add(bi)
    return res  # gt_index -> ocr_index
def under(bbox, seals):
    for s in seals:
        x1=max(bbox[0],s[0]);y1=max(bbox[1],s[1]);x2=min(bbox[2],s[2]);y2=min(bbox[3],s[3])
        if x2>x1 and y2>y1:
            inter=(x2-x1)*(y2-y1); ta=(bbox[2]-bbox[0])*(bbox[3]-bbox[1])
            if ta>0 and inter/ta>0.05: return True
    return False
pagedir = sys.argv[1]
gt={}
for ln in open(GT, encoding='utf-8'):
    if not ln.strip(): continue
    d=json.loads(ln); img=d['images'][0]; stem=os.path.splitext(os.path.basename(img))[0]
    gt[stem]=json.loads(d['messages'][1]['content'])
# per-image: list of (correct01, matched01, under)
per=[]
for stem,std in gt.items():
    pf=os.path.join(pagedir, stem+'.json')
    ocr=[]
    if os.path.exists(pf):
        try:
            j=json.load(open(pf,encoding='utf-8'))
            ocr=j if isinstance(j,list) else j.get('elements',[])
        except Exception: ocr=[]
    ocr=[e for e in ocr if isinstance(e,dict) and 'bbox' in e and len(e['bbox'])>=4]
    seals=[e['bbox'] for e in std if e.get('category')=='Picture']
    m=match(ocr, std)
    rows=[]
    for gi,s in enumerate(std):
        if s.get('category') in ('Picture','Table'): continue
        u=under(s['bbox'], seals)
        if gi in m:
            c=1 if norm(ocr[m[gi]].get('text',''))==norm(s.get('text','')) else 0
            rows.append((c,1,u))
        else:
            rows.append((0,0,u))  # 漏检
    per.append((stem,rows))
def rep(name, sel):
    # 检测召回 + headline(逐图matched exact均值) + strict(correct/all,漏检=错)
    matched=total=correct=0; img_head=[]; img_strict=[]
    for stem,rows in per:
        f=[(c,mm) for c,mm,u in rows if sel(u)]
        if not f: continue
        mt=[c for c,mm in f if mm]  # matched 上的 correct
        total+=len(f); matched+=sum(mm for c,mm in f); correct+=sum(c for c,mm in f)
        if mt: img_head.append(np.mean(mt))
        img_strict.append(np.mean([c for c,mm in f]))
    rec=matched/total if total else 0
    head=np.mean(img_head) if img_head else 0
    strict=np.mean(img_strict) if img_strict else 0
    print(f"  {name:6} 检测召回={rec:.3f}({matched}/{total}) | headline(匹配exact逐图)={head:.4f} | strict(漏检=错逐图)={strict:.4f} | 池化correct={correct}/{total}={correct/total if total else 0:.4f}")
print(f"=== PP-OCRv6 端到端 pagedir={os.path.basename(pagedir)} ===")
rep('全体', lambda u: True)
rep('章下', lambda u: u)
rep('非章下', lambda u: not u)
print("对标(端到端headline章下): MinerU红通道0.831 / ours0.808 / dots0.773 / DocDiff0.759 ;GT-crop上界(recall=1)PaddleOCR-VL章下0.824")
