# Usage : python3 verifier-page-entiere.py carte.pdf extraction.json
import sys
# controle independant : toutes les cases colorees de la page, sans zone predefinie
import json,pypdfium2 as q,numpy as np,pdfplumber
from collections import Counter
D=json.load(open(sys.argv[2]));d=q.PdfDocument(sys.argv[1]);p=pdfplumber.open(sys.argv[1])
F=[(0.9766,0.3201,0.027),(1.0,0.7227,0.4409)]
for pg in(0,1):
    a=np.asarray(d[pg].render(scale=6).to_pil().convert('RGB')).astype(int);r,g,b=a[...,0],a[...,1],a[...,2]
    area={k:m.sum()/36 for k,m in dict(fort=(r>230)&(g<130)&(b<60),modere=(r>230)&(g>160)&(g<205)&(b<150)).items()}
    tot=Counter()
    for x in p.pages[pg].rects:
        for k,c in zip(('fort','modere'),F):
            v=x['non_stroking_color']
            if x['fill'] and v and len(v)==3 and all(abs(i-j)<.02 for i,j in zip(v,c)): tot[k]+=round(x['width']/9.03)*round(x['height']/9.03) if x['height']>6 else 0
    ex=Counter(v.rstrip('!') for x in D if (x['role']=='substrat')==(pg==0) for v in x['cyp'].values())
    print(pg+1,'surface/case',{k:round(v/(9.03*9.03),1) for k,v in area.items()},'rectangles page entiere',dict(tot),'extraites',dict(ex),'! page',sum(c['text']=='!' for c in p.pages[pg].chars),'! extraits',sum('!' in v for x in D if (x['role']=='substrat')==(pg==0) for v in x['cyp'].values()))
subs=[x['nom'] for x in D if x['role']=='substrat'];print(len(subs),subs)
