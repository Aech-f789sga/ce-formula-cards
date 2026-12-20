import json,re,difflib,collections,sys

rows=json.load(open('pdf_corpus.json',encoding='utf-8'))
s=open('../terms.js',encoding='utf-8').read().split('\nwindow.TERMS.keyIndex=')[0]
d=json.loads(s[s.index('{'):s.rindex('}')+1])
items=d['items']

def norm_term(t): return re.sub(r'[^a-z0-9]','',t.lower())
def norm_def(t): return ' '.join(re.findall(r'[a-z0-9]+',t.lower()))
def sim(a,b): return difflib.SequenceMatcher(None,norm_def(a),norm_def(b)).ratio()
def src_cat(r):
    key,cat,page,term,body=r
    if key=='highway': return 'ports' if page>=26 else 'highway'
    return key

by=collections.defaultdict(list)
for r in rows: by[norm_term(r[3])].append(r)

un=[]
for it in items:
    cat=it['cat']
    cands=[r for r in by.get(norm_term(it['t']),[]) if src_cat(r)==cat]
    if not cands:
        best=None
        for r in rows:
            if src_cat(r)!=cat: continue
            sc=difflib.SequenceMatcher(None,norm_term(it['t']),norm_term(r[3])).ratio()
            if sc>0.82 and (best is None or sc>best[0]): best=(sc,r)
        if best: cands=[best[1]]
    if not cands: un.append(it)

print(len(un),'unmatched')
for it in un:
    print('='*100)
    print(f"#{it['i']} [{it['cat']}] {it['t']} sec={it.get('sec')} p={it.get('p')}")
    print('DECK:',it['d'])
    cand=sorted([r for r in rows if src_cat(r)==it['cat']], key=lambda r:-sim(it['d'],r[4]))[:2]
    for r in cand:
        print(f"  CAND p{r[2]} {r[3]!r} sim={sim(it['d'],r[4]):.2f}:", r[4][:400])
