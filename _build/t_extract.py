import json, re, collections, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
raw = open(os.path.join(ROOT, "terms.js"), encoding="utf-8").read()
data = json.loads(raw[len("window.TERMS = "):].rstrip(";\n"))
items = data["items"]
print("items", len(items))

def words(s):
    return re.findall(r"[A-Za-z][A-Za-z'\-\u2019]*", s)

cnt = collections.Counter()
for it in items:
    for w in words(it["t"]):
        cnt[w.lower()] += 1
    for w in words(it["d"]):
        cnt[w.lower()] += 1

open(os.path.join(HERE, "words.txt"), "w", encoding="utf-8").write(
    "\n".join(f"{w}\t{c}" for w, c in cnt.most_common()))

with open(os.path.join(HERE, "dump.txt"), "w", encoding="utf-8") as f:
    for it in items:
        f.write(f"#{it['i']}\t[{it['cat']}/{it['sec']}]\t{it['t']}\n")
        f.write(f"   D: {it['d']}\n")
print("distinct words", len(cnt))
