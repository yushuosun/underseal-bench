#!/usr/bin/env python3
# recognition-only crop OCR(跳过layout分类→修"小crop被判image返回空") + no-repeat修复读. 用法: python x.py <cropdir> <out.jsonl>
import sys,os,json,torch
from PIL import Image
from transformers import AutoModelForImageTextToText, AutoProcessor
from mineru_vl_utils import MinerUClient
from mineru_vl_utils.mineru_client import MinerUSamplingParams
M="os.environ.get("MINERU_MODEL_PATH","MinerU2.5-Pro-1.2B")"
CD,OUT=sys.argv[1],sys.argv[2]
model=AutoModelForImageTextToText.from_pretrained(M,torch_dtype=torch.bfloat16,device_map='cuda',trust_remote_code=True).eval()
proc=AutoProcessor.from_pretrained(M,trust_remote_code=True,use_fast=True)
cli=MinerUClient(backend='transformers',model=model,processor=proc)
params=MinerUSamplingParams(no_repeat_ngram_size=20,repetition_penalty=1.12,max_new_tokens=512)
meta=[json.loads(l) for l in open(os.path.join(CD,'meta.jsonl'),encoding='utf-8')]
out=open(OUT,'w',encoding='utf-8'); n=0
for m in meta:
    im=Image.open(os.path.join(CD,m['crop'])).convert('RGB')
    try:
        r=cli.client.predict(im, '\nText Recognition:', params)
        txt=r.text if hasattr(r,'text') else (r if isinstance(r,str) else '')
    except Exception as e: txt=''
    out.write(json.dumps({**m,'pred':txt},ensure_ascii=False)+'\n'); n+=1
    if n%80==0: print(n,flush=True)
out.close(); print('done',n)
