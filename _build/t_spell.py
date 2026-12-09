import re, collections, os
from spellchecker import SpellChecker

HERE = os.path.dirname(os.path.abspath(__file__))
sp = SpellChecker()
rows = [l.rstrip("\n").split("\t") for l in open(os.path.join(HERE, "words.txt"), encoding="utf-8")]
rows = [(w, int(c)) for w, c in rows if w]

known_extra = set()
unk = []
for w, c in rows:
    base = w.strip("'-")
    if not base:
        continue
    if base in sp:
        continue
    unk.append((w, c))

unk.sort(key=lambda x: -x[1])
print("unknown", len(unk))
with open(os.path.join(HERE, "unknown.txt"), "w", encoding="utf-8") as f:
    for w, c in unk:
        cand = sp.candidates(w)
        cand = sorted(cand)[:4] if cand else []
        f.write(f"{c:5d}  {w:28s} {' '.join(cand)}\n")
print("\n".join(f"{c:5d} {w}" for w, c in unk[:80]))
