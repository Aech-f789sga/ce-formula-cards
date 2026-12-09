import json, re, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "terms.js")
raw = open(SRC, encoding="utf-8").read()
head = "window.TERMS = "
data = json.loads(raw[len(head):].rstrip(";\n"))
items = data["items"]

def option_key(title):
    ws = re.sub(r"[^a-z0-9 ]", " ", title.lower()).split()
    out = []
    for w in ws:
        if len(w) > 4 and w.endswith("ies"):
            w = w[:-3] + "y"
        elif len(w) > 4 and re.search(r"(ses|xes|ches|shes)$", w):
            w = w[:-2]
        elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(w)
    return " ".join(out)

removed = 0
for it in items:
    k = option_key(it["t"])
    keep = []
    for j in it["near"]:
        if j != it["i"] and option_key(items[j]["t"]) == k:
            removed += 1
            continue
        keep.append(j)
    it["near"] = keep

print("near entries removed (plural twins):", removed)

# verify every question can still build 4 distinct options
short = 0
for it in items:
    keys = {option_key(it["t"])}
    n = 1
    for j in it["near"]:
        k = option_key(items[j]["t"])
        if k in keys:
            continue
        keys.add(k)
        n += 1
        if n >= 4:
            break
    if n < 4:
        pool = {option_key(x["t"]) for x in items if x["cat"] == it["cat"]}
        if len(pool | keys) < 4:
            short += 1
print("items that cannot reach 4 options even with fallback:", short)

open(SRC, "w", encoding="utf-8").write(
    head + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";")
print("written")
