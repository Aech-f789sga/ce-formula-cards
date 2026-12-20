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
def page_text(key,page):
    doc=docs[key]
    out=[]
    for p in (page-1,page,page+1):
        if 0<=p<len(doc): out.append(doc[p].get_text())
    return ' '.join(out).lower()

STOP=set('''about above after again against because been before being below between both cannot could does doing down during each either from further have having here into itself just more most much must near need only other over same should some such than that their them then there these they this those through under until very were what when where which while will with within without would your also used using means mean where when'''.split())

def words(t):
    return [w for w in re.findall(r"[a-z][a-z0-9\-']+",t.lower()) if len(w)>=4 and w not in STOP]

res=[]
for it in items:
    r=aud.get(it['i'])
    if not r: continue
    key=r['src_file']; page=r['src_p']
    pt=page_text(key,page)
    miss=[w for w in words(it['d']) if w not in pt]
    if len(miss)>=2 or (len(miss)==1 and len(words(it['d']))<=12):
        res.append((it,r,miss))

print(len(res),'flagged')
for it,r,miss in sorted(res,key=lambda x:-len(x[2])):
    print('='*100)
    print(f"#{it['i']} [{it['cat']}] {it['t']}  src={r['src_t']!r} p{r['src_p']} missing={miss}")
    print('DECK:',it['d'])
    print('PDF :',r['src_d'])
