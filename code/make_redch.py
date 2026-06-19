#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 红通道去章:取R通道作灰度(红墨在R通道近白→消失,黑字低值→保留)。零成本,只对红章有效。
# 用法: python make_redch.py <gt.jsonl> <imgbase> <outdir>
import sys, json, os
from PIL import Image
import numpy as np
gt, imgbase, outdir = sys.argv[1:4]
os.makedirs(outdir, exist_ok=True)
n=0
for ln in open(gt, encoding='utf-8'):
    if not ln.strip(): continue
    d=json.loads(ln); name=os.path.basename(d['images'][0]); stem=os.path.splitext(name)[0]
    img=Image.open(os.path.join(imgbase, name)).convert('RGB')
    r=np.asarray(img)[:,:,0]
    Image.fromarray(np.stack([r,r,r],-1)).save(os.path.join(outdir, stem+'.png'))
    n+=1
print('redch done', n, '->', outdir)
