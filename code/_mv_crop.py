#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# MV-Union: 对每个章下GT框, 从原图裁紧+上采样到≥min_side, 多尺度(行级1x紧裁 + 章区2x扩裁), 存crop+meta供MinerU重OCR.
# 用法: python _mv_crop.py <gt.jsonl> <imgdir> <outdir> [min_side=128]
import sys, os, json
from PIL import Image
GT,IMGDIR,OUT=sys.argv[1],sys.argv[2],sys.argv[3]
MINSIDE=int(sys.argv[4]) if len(sys.argv)>4 else 128
os.makedirs(OUT,exist_ok=True); meta=[]
def us(bb,seals):
    for s in seals:
        x1=max(bb[0],s[0]);y1=max(bb[1],s[1]);x2=min(bb[2],s[2]);y2=min(bb[3],s[3])
        if x2>x1 and y2>y1 and (x2-x1)*(y2-y1)/max(1,(bb[2]-bb[0])*(bb[3]-bb[1]))>0.05:return True
    return False
for ln in open(GT,encoding='utf-8'):
    if not ln.strip():continue
    d=json.loads(ln); stem=os.path.splitext(os.path.basename(d['images'][0]))[0]
    std=json.loads(d['messages'][1]['content']); seals=[g['bbox'] for g in std if g.get('category')=='Picture']
    if not seals:continue
    ip=None
    for e in ('.jpg','.png','.jpeg'):
        c=os.path.join(IMGDIR,stem+e)
        if os.path.exists(c): ip=c;break
    if not ip:continue
    im=Image.open(ip).convert('RGB'); W,H=im.size
    for bi,g in enumerate(std):
        if g.get('category') in ('Picture','Table'):continue
        bb=g['bbox']
        if not us(bb,seals):continue
        x1,y1,x2,y2=[int(v) for v in bb]
        # 行级紧裁(pad小) + 章区扩裁(pad大), 各上采样
        for tag,padf in [('line',0.15),('ctx',0.6)]:
            pw=int((x2-x1)*padf)+8; ph=int((y2-y1)*padf)+8
            cx1,cy1,cx2,cy2=max(0,x1-pw),max(0,y1-ph),min(W,x2+pw),min(H,y2+ph)
            crop=im.crop((cx1,cy1,cx2,cy2)); cw,ch=crop.size
            if min(cw,ch)<MINSIDE:
                sc=MINSIDE/min(cw,ch); crop=crop.resize((int(cw*sc),int(ch*sc)),Image.LANCZOS)
            fn=f'{stem}__{bi}__{tag}.jpg'; crop.save(os.path.join(OUT,fn),quality=95)
            meta.append({'crop':fn,'stem':stem,'box':bi,'tag':tag,'gold':g.get('text','')})
open(os.path.join(OUT,'meta.jsonl'),'w',encoding='utf-8').write('\n'.join(json.dumps(m,ensure_ascii=False) for m in meta))
print(f'生成 {len(meta)} 章下crop(行级+章区2尺度), min_side={MINSIDE}')
