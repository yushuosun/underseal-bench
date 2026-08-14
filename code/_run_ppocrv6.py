#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PP-OCRv6_medium 全量跑 eval_50 → 每页 {stem}.json = [{bbox:[x1,y1,x2,y2], text}]
import sys, os, json, glob
from paddleocr import PaddleOCR
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import require_path
OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else "_ppocrv6_pred"
IMG_DIR = require_path("UNDERSEAL_EVAL50_IMG", "eval_50 image directory",
                      sys.argv[2] if len(sys.argv) > 2 else None)
os.makedirs(OUT_DIR, exist_ok=True)
ocr = PaddleOCR(text_detection_model_name="PP-OCRv6_medium_det",
                text_recognition_model_name="PP-OCRv6_medium_rec",
                use_doc_orientation_classify=False, use_doc_unwarping=False,
                use_textline_orientation=False, enable_mkldnn=False)
imgs = sorted(glob.glob(os.path.join(IMG_DIR, "*.jpg")) + glob.glob(os.path.join(IMG_DIR, "*.png")))
for k, img in enumerate(imgs):
    stem = os.path.splitext(os.path.basename(img))[0]
    elements = []
    try:
        for r in ocr.predict(input=img):
            j = r.json; inner = j.get('res', j) if isinstance(j, dict) else j
            boxes = inner.get('rec_boxes'); texts = inner.get('rec_texts'); scores = inner.get('rec_scores')
            if boxes is None or texts is None: continue
            for i, (b, t) in enumerate(zip(boxes, texts)):
                bb = [int(b[0]), int(b[1]), int(b[2]), int(b[3])]
                sc = float(scores[i]) if scores is not None and i < len(scores) else 1.0
                elements.append({"bbox": bb, "text": str(t), "score": sc})
    except Exception as e:
        print(f"[{k+1}/{len(imgs)}] {stem} ERROR {str(e)[:120]}", flush=True)
    json.dump(elements, open(os.path.join(OUT_DIR, stem + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(f"[{k+1}/{len(imgs)}] {stem}: {len(elements)} boxes", flush=True)
print("RUN_DONE", len(imgs))
