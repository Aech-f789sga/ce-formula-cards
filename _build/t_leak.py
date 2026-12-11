"""Find definitions that give away their own term (answer leak)."""
import json, re, sys

raw = open("../terms.js", encoding="utf-8").read()
items = json.loads(raw[len("window.TERMS = "):].rstrip(";\n"))["items"]

STOP = {"of", "the", "a", "an", "and", "in", "on", "for", "to", "with", "by", "at",
        "or", "vs", "versus", "per", "from", "as", "is", "its"}


def words(s):
    s = s.replace("'", "").replace("\u2019", "")
    return re.findall(r"[a-z0-9]+", s.lower())


def stems(w):
    """crude stem family so 'consolidate' matches 'consolidation'."""
    out = {w}
    for suf, rep in (("ations", "ate"), ("ation", "ate"), ("ating", "ate"),
                     ("ated", "ate"), ("ates", "ate"),
                     ("ions", ""), ("ion", ""), ("ing", ""), ("ed", ""),
                     ("ies", "y"), ("es", ""), ("s", ""), ("al", ""),
                     ("ly", ""), ("ment", ""), ("ments", "")):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            out.add(w[: -len(suf)] + rep)
    # also drop trailing e for comparison
    out |= {x[:-1] for x in list(out) if x.endswith("e") and len(x) > 4}
    return {x for x in out if len(x) >= 4}


def key_tokens(title):
    ws = [w for w in words(title) if w not in STOP]
    return ws


rows = []
for it in items:
    t, d = it["t"], it["d"]
    tw = key_tokens(t)
    if not tw:
        continue
    dw = words(d)
    dset = set(dw)
    dstems = set()
    for w in dw:
        dstems |= stems(w)
    hit_full = False
    hits = []
    # full title as a phrase
    tnorm = " ".join(tw)
    dnorm = " ".join(dw)
    if len(tw) > 1 and tnorm in dnorm:
        hit_full = True
    for w in tw:
        if w in dset or (stems(w) & dstems):
            hits.append(w)
    if hit_full or hits:
        rows.append((it["i"], t, hits, hit_full, d))

rows.sort(key=lambda r: (-len(r[2]), r[0]))
print("items", len(items), "leaking", len(rows))
print()
for i, t, hits, full, d in rows:
    print(f"#{i}  {t}")
    print(f"   hit={hits} full={full}")
    print(f"   {d}")
    print()
