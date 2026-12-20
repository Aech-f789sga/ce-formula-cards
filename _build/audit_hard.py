import json,re,sys
import fitz

BASE=r'C:\Users\gamao\Downloads\drive-download-20261018T054114Z-1-001'
FILES={
 'geotech':'GEOTECHNICAL ENGINEERING TERMS.pdf',
 'hydraulics':'FLUID MECHANICS  AND HYDRAULICS TERMS.pdf',
 'structural':'STRUCTURAL ENGINEERING  AND CONSTRUCTION TERMS.pdf',
 'transport':'Definition of Terms.pdf',
 'highway':'HIGHWAY AND TRANSPORTAION ENGINEERING TERMS & PORTS AND HARBOR TERMS.pdf',
}
s=open('../terms.js',encoding='utf-8').read().split('\nwindow.TERMS.keyIndex=')[0]
d=json.loads(s[s.index('{'):s.rindex('}')+1])
items=d['items']
aud={r['i']:r for r in json.load(open('audit_vs_pdf.json',encoding='utf-8'))}

docs={k:fitz.open(BASE+'\\'+v) for k,v in FILES.items()}
FULL={k:' '.join(p.get_text() for p in doc).lower() for k,doc in docs.items()}
FULLN={k:re.sub(r'[^a-z0-9]','',t) for k,t in FULL.items()}

STOP=set('''about above after again against because been before being below between both cannot could does doing down during each either from further have having here into itself just more most much must near need only other over same should some such than that their them then there these they this those through under until very were what when where which while will with within without would your also used using means mean'''.split())

def hard_tokens(orig,low):
    # numbers/units + proper nouns/abbrev
    toks=[]
    for m in re.finditer(r"[A-Za-z0-9][A-Za-z0-9\.\-/%']*",orig):
        w=m.group(0)
        lw=w.lower()
        if re.search(r'\d',w):
            toks.append(('num',w)); continue
        if len(w)>=2 and (w[0].isupper() and not m.start()==0) and lw not in STOP:
            toks.append(('prop',w))
    return toks

res=[]
for it in items:
    r=aud.get(it['i'])
    if not r: continue
    key=r['src_file']
    full=FULL[key]; fulln=FULLN[key]
    miss=[]
    for kind,w in hard_tokens(it['d'],full):
        lw=w.lower().strip(".'-")
        if kind=='num':
            if lw not in full and re.sub(r'[^a-z0-9]','',lw) not in fulln: miss.append(w)
        else:
            if lw not in full and re.sub(r'[^a-z]','',lw) not in fulln: miss.append(w)
    if miss:
        res.append((it,r,miss))

print(len(res),'flagged')
for it,r,miss in sorted(res,key=lambda x:-len(x[2])):
    print('='*100)
    print(f"#{it['i']} [{it['cat']}] {it['t']}  src={r['src_t']!r} p{r['src_p']} missing={miss}")
    print('DECK:',it['d'])
    print('PDF :',r['src_d'])
