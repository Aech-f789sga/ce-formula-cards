import json,re,difflib,collections

rows=json.load(open('pdf_corpus.json',encoding='utf-8'))
s=open('../terms.js',encoding='utf-8').read().split('\nwindow.TERMS.keyIndex=')[0]
d=json.loads(s[s.index('{'):s.rindex('}')+1])
items=d['items']

def norm_term(t): return re.sub(r'[^a-z0-9]','',t.lower())
def norm_def(t): return ' '.join(re.findall(r'[a-z0-9]+',t.lower()))
def sim(a,b): return difflib.SequenceMatcher(None,norm_def(a),norm_def(b)).ratio()

SRC_CAT={'geotech':'geotech','hydraulics':'hydraulics','structural':'structural','transport':'transport','highway':'highway'}
def src_cat(r):
    key,cat,page,term,body=r
    if key=='highway': return 'ports' if page>=26 else 'highway'
    return key

by=collections.defaultdict(list)
for r in rows:
    by[norm_term(r[3])].append(r)

matched=[]; unmatched=[]
for it in items:
    cat=it['cat']
    cands=[r for r in by.get(norm_term(it['t']),[]) if src_cat(r)==cat]
    if not cands:
        # fuzzy within same source cat
        best=None
        for r in rows:
            if src_cat(r)!=cat: continue
            sc=difflib.SequenceMatcher(None,norm_term(it['t']),norm_term(r[3])).ratio()
            if sc>0.82 and (best is None or sc>best[0]): best=(sc,r)
        if best: cands=[best[1]]
    if not cands:
        unmatched.append(it); continue
    # pick candidate whose def is closest
    best=max(cands,key=lambda r:sim(it['d'],r[4]))
    matched.append((it,best,sim(it['d'],best[4])))

print('deck items',len(items),'matched',len(matched),'unmatched',len(unmatched))
for it in unmatched: print('  UNMATCHED',it['i'],it['cat'],'|',it['t'],'::',it['d'][:80])
buckets=collections.Counter()
for it,r,sc in matched:
    b='>=0.95' if sc>=0.95 else '0.85-0.95' if sc>=0.85 else '0.70-0.85' if sc>=0.70 else '0.50-0.70' if sc>=0.50 else '<0.50'
    buckets[b]+=1
print(buckets)
json.dump([{'i':it['i'],'cat':it['cat'],'t':it['t'],'d':it['d'],'src_t':r[3],'src_d':r[4],'src_p':r[2],'src_file':r[0],'sim':round(sc,3)} for it,r,sc in matched],open('audit_vs_pdf.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
