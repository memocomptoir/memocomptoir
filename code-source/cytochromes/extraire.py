# Usage : python3 extraire.py carte.pdf extraction.json
import sys
import pdfplumber,json,re,collections
C=['1A2','2B6','2C8','2C9','2C19','2D6','2E1','3A4/5','Pgp']
F={'fort':(0.9766,0.3201,0.027),'modere':(1.0,0.7227,0.4409)}
def col(c):
    for k,v in F.items():
        if c and len(c)==3 and all(abs(a-b)<.02 for a,b in zip(c,v)): return k
pdf=pdfplumber.open(sys.argv[1]); out=[]; orphan=[]; marks=0
Z=[('substrat',0,[77,243,410],60,760,168),('inhibiteur',1,[94,259,425],25,330,184),('inducteur',1,[94,259,425],406,502,184)]
for role,pg,xs,y0,y1,_ in Z:
    p=pdf.pages[pg]; W=p.extract_words(extra_attrs=['size'])
    cells=[(r['x0'],r['x1'],(r['top']+r['bottom'])/2,col(r['non_stroking_color'])) for r in p.rects if r['fill'] and col(r['non_stroking_color'])]
    for bi,x in enumerate(xs):
        left=[0,166,332][bi] if pg==0 else [17,182,348][bi]
        ws=[w for w in W if left-1<=w['x0']<x-2+ (40 if 0 else 0) and y0<(w['top']+w['bottom'])/2<y1]
        rows=collections.OrderedDict()
        for w in sorted(ws,key=lambda w:(round((w['top']+w['bottom'])/2),w['x0'])):
            m=(w['top']+w['bottom'])/2
            k=next((k for k in rows if abs(k-m)<4),m); rows.setdefault(k,[]).append(w)
        R=[]
        for k,v in rows.items():
            n=' '.join(w['text'] for w in sorted(v,key=lambda w:w['x0']))
            if n.startswith('Tableau'):continue
            R.append(dict(nom=n,y=k,role=role,cyp={}))
        for a,b,m,c in cells:
            if y0<m<y1 and x-6<(a+4)<x+9*9.1+4:
                near=[r for r in R if abs(r['y']-m)<4.6]
                if not near: orphan.append((role,a,m,c));continue
                r=min(near,key=lambda r:abs(r['y']-m))
                for j in range(round((b-a)/9)):
                    i=round((a+j*9.03+4.5-(x+4.5))/9.03)
                    if 0<=i<9:
                        if C[i] in r['cyp']: orphan.append(('double',r['nom'],C[i]))
                        r['cyp'][C[i]]=c
                    else: orphan.append(('col',r['nom'],i))
        for w in W:
            if w['text'].strip('!')=='' and y0<(m:=(w['top']+w['bottom'])/2)<y1 and x-3<w['x0']<x+84:
                r=min(R,key=lambda r:abs(r['y']-m)); i=int((w['x0']-x+1)/9.03); marks+=1
                if C[i] in r['cyp']: r['cyp'][C[i]]+='!'
                else: orphan.append(('mark',r['nom'],C[i]))
        out+=R
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False)
print(collections.Counter(r['role'] for r in out),len({r['nom'] for r in out}),'cases',sum(len(r['cyp']) for r in out),'marks',marks)
print('sans case',[(r['role'],r['nom']) for r in out if not r['cyp']]);print('orphelins',orphan)
for r in out:
    if r['nom'] in('clopidogrel','codéine','clarithromycine','amitriptyline','tramadol','millepertuis','rifampicine','apixaban','paracétamol','oméprazole','fluoxétine','carbamazépine','oxycodone','sertraline','légumes (chou, brocoli)','chardon marie (silibinine)'): print(r['role'],r['nom'],r['cyp'])
