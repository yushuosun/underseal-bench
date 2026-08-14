#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 引用核验:从 PAPER_v1.md References 提 arxiv ID,查 arxiv API 真实标题(自己查,不走DeepSeek后端)
import os, re, urllib.request, sys
import xml.etree.ElementTree as ET
paper_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "paper", "PAPER.md")
paper = open(paper_path, encoding="utf-8").read()
refs = paper.split("## References")[-1]
ids = sorted(set(re.findall(r'\b(\d{4}\.\d{4,5})\b', refs)))
print("References 中 arxiv IDs:", len(ids))
ns = {'a': 'http://www.w3.org/2005/Atom'}
found = {}
B = 12
for i in range(0, len(ids), B):
    batch = ids[i:i+B]
    url = "http://export.arxiv.org/api/query?id_list=" + ",".join(batch) + "&max_results=50"
    try:
        xml = urllib.request.urlopen(url, timeout=40).read()
        root = ET.fromstring(xml)
        for e in root.findall('a:entry', ns):
            idu = e.find('a:id', ns).text or ''
            title = (e.find('a:title', ns).text or '').strip().replace('\n', ' ')
            title = re.sub(r'\s+', ' ', title)
            m = re.search(r'(\d{4}\.\d{4,5})', idu)
            if m and title and 'Error' not in title:
                found[m.group(1)] = title
    except Exception as ex:
        print("batch err", batch, str(ex)[:120])
print("="*80)
miss = []
for idv in ids:
    t = found.get(idv)
    if t:
        print(f"OK  {idv}: {t[:88]}")
    else:
        print(f"??? {idv}: *** NOT FOUND on arxiv ***")
        miss.append(idv)
print("="*80)
print(f"解析到 {len(found)}/{len(ids)};未找到 {len(miss)}: {miss}")
