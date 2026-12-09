import json, re, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
raw = open(os.path.join(ROOT, "terms.js"), encoding="utf-8").read()
items = json.loads(raw[len("window.TERMS = "):].rstrip(";\n"))["items"]

targets = [l.split()[1] for l in open(os.path.join(HERE, "unknown.txt"), encoding="utf-8") if l.strip()]
want = set(targets)
if len(sys.argv) > 1:
    want = set(sys.argv[1:])

for it in items:
    for field in ("t", "d"):
        s = it[field]
        for m in re.finditer(r"[A-Za-z][A-Za-z'\-\u2019]*", s):
            w = m.group(0).lower()
            if w in want:
                a, b = max(0, m.start() - 55), min(len(s), m.end() + 55)
                print(f"#{it['i']:4d} {field} |{w}| ...{s[a:b]}...")
