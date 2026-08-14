#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 忠实复刻官方 eval_image.py 的 OCR_Eval 度量(逐图text_accuracy=匹配框内exact-match均值, 再对图取均值).
# 两种输入:
#  (A) --pagedir DIR : 每页一个 {stem}.json = 模型整页输出[{bbox,category,text}] (dots.ocr路径). 用完整IoU匹配.
#  (B) --blocks FILE.jsonl : 每块记录{page,bbox,category,gold,pred,under_seal} (GT框裁块, recall=1视为全matched).
# GT: eval_50.jsonl(官方). 输出 overall + 章下子集, 各给"逐图均值"(官方headline)与"池化"两种.
import sys, os, json, re, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import require_path
def normalize_text(text):
    if not text: return ""
    text=re.sub(r'\s+','',text)
    for ch,en in {"，":",","；":";","：":":","！":"!","？":"?","（":"(","）":")","【":"[","】":"]"," ":""}.items():
        text=text.replace(ch,en)
    return text.strip()
def iou(b1,b2):
    x1=max(b1[0],b2[0]);y1=max(b1[1],b2[1]);x2=min(b1[2],b2[2]);y2=min(b1[3],b2[3])
    if x2<x1 or y2<y1: return 0.0
    inter=(x2-x1)*(y2-y1); a1=(b1[2]-b1[0])*(b1[3]-b1[1]); a2=(b2[2]-b2[0])*(b2[3]-b2[1])
    u=a1+a2-inter; return inter/u if u>0 else 0.0
def match(ocr,std,th=0.5):
    used=set(); res=[]
    for i,o in enumerate(ocr):
        best=0; bj=None
        for j,s in enumerate(std):
            if j in used: continue
            v=iou(o['bbox'],s['bbox'])
            if v>best and v>=th: best=v; bj=j
        if bj is not None: res.append((i,bj)); used.add(bj)
    return res
def under_seal(bbox,seals):
    for s in seals:
        x1=max(bbox[0],s[0]);y1=max(bbox[1],s[1]);x2=min(bbox[2],s[2]);y2=min(bbox[3],s[3])
        if x2>x1 and y2>y1:
            inter=(x2-x1)*(y2-y1); ta=(bbox[2]-bbox[0])*(bbox[3]-bbox[1])
            if ta>0 and inter/ta>0.05: return True
    return False
ap=argparse.ArgumentParser()
ap.add_argument('--gt', default='')
ap.add_argument('--pagedir',default=''); ap.add_argument('--blocks',default='')
a=ap.parse_args()
a.gt=require_path('UNDERSEAL_EVAL50_GT','eval_50 ground-truth jsonl',a.gt)
# 读官方GT
gt={}
for ln in open(a.gt,encoding='utf-8'):
    if not ln.strip(): continue
    d=json.loads(ln); img=d['images'][0]; stem=os.path.splitext(os.path.basename(img))[0]
    gt[stem]=json.loads(d['messages'][1]['content'])
# 收集逐图 (text_sim列表, under标志列表)
per_img=[]   # (stem, [(sim, under_flag)])
if a.blocks:
    rows=[json.loads(l) for l in open(a.blocks,encoding='utf-8') if l.strip()]
    bypage={}
    for r in rows: bypage.setdefault(os.path.splitext(r['page'])[0],[]).append(r)
    for stem,brs in bypage.items():
        sims=[]
        for r in brs:
            if r.get('category') in ('Picture','Table'): continue
            sim=1.0 if normalize_text(r['pred'])==normalize_text(r['gold']) else 0.0
            sims.append((sim, bool(r.get('under_seal'))))
        per_img.append((stem,sims))
else:
    for stem,std in gt.items():
        pf=os.path.join(a.pagedir,stem+'.json');
        if not os.path.exists(pf):
            per_img.append((stem,[])); continue
        try:
            j=json.load(open(pf,encoding='utf-8'))
            ocr=j.get('elements',j) if isinstance(j,(dict,)) else j
        except Exception: ocr=[]
        ocr=[e for e in ocr if isinstance(e,dict) and 'bbox' in e and isinstance(e['bbox'],(list,tuple)) and len(e['bbox'])>=4]
        seals=[e['bbox'] for e in std if e.get('category')=='Picture']
        ms=match(ocr,std)
        sims=[]
        for oi,si in ms:
            if std[si].get('category') in ('Picture','Table'): continue
            sim=1.0 if normalize_text(ocr[oi].get('text',''))==normalize_text(std[si].get('text','')) else 0.0
            sims.append((sim, under_seal(std[si]['bbox'],seals)))
        per_img.append((stem,sims))
# 度量
def report(name,sel):
    # 逐图均值(官方headline) + 池化
    img_means=[]; pc=pt=0
    for stem,sims in per_img:
        f=[s for s,u in sims if sel(u)]
        if f:
            img_means.append(np.mean(f)); pc+=sum(f); pt+=len(f)
    avg=np.mean(img_means) if img_means else 0
    print(f"  {name:8} 逐图均值(官方headline)={avg:.4f}  池化={pc/pt:.4f} ({int(pc)}/{pt}) 参与图数={len(img_means)}")
src=a.blocks or a.pagedir
print(f"=== 忠实官方度量 src={os.path.basename(src)} ===")
report('全体', lambda u: True)
report('章下', lambda u: u)
report('非章下', lambda u: not u)
