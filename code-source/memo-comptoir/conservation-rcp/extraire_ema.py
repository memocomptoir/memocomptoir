"""RCP européens (ema/*.pdf) : rubriques 6.3 et 6.4 de chaque RCP de l'annexe I, avec les produits qu'il couvre."""
import re,subprocess,json,sys,unicodedata
from pathlib import Path
I=Path(__file__).parent
sa=lambda s:unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().upper()
def lignes(pdf):
    t=subprocess.run(['pdftotext','-layout',str(pdf),'-'],capture_output=True).stdout.decode('utf-8','replace')
    L=[]
    for page in t.split('\f'):
        P=[l for l in page.split('\n') if not re.match(r'\s*VV-[A-Z]+-\d+',l)]   # numéro interne en pied de page
        while P and not P[-1].strip(): P.pop()
        if P and re.fullmatch(r'\s*\d{1,3}(\s*/\s*\d+)?\s*',P[-1]): P.pop()
        while P and not P[-1].strip(): P.pop()
        while P and not P[0].strip(): P.pop(0)
        L.append('\x0c'); L+=P
    return L
PUCE=re.compile(r'^\s*([•\-–·○▪o])\s+')
def recoller(L):
    """Lignes du PDF -> paragraphes. Rend aussi True si un tableau (colonnes) est présent."""
    out=[];neuf=True;tab=False;saut=False;court=False
    for l in L:
        if l=='\x0c': saut=True; continue
        if not l.strip():
            if not saut: neuf=True
            continue
        x=re.sub(r'\s+',' ',l).strip()
        if re.search(r'\S {4,}\S',PUCE.sub('',l)): tab=True
        x=PUCE.sub('• ',x) if PUCE.match(l) else x
        if saut:                                   # la phrase continue-t-elle sur la page suivante ?
            if out and re.search(r'[.:;!?]$',out[-1]): neuf=True
            saut=False
        if court and re.match(r'[A-ZÀÉÊ]',x): neuf=True
        court=len(l.rstrip())<62
        if neuf or x.startswith('• ') or not out: out.append(x)
        else: out[-1]+=' '+x
        neuf=False
    t='\n'.join(out)
    t=re.sub(r'([x×] ?10)(\d{1,2})\b',lambda m:m[1]+m[2].translate(str.maketrans('0123456789','⁰¹²³⁴⁵⁶⁷⁸⁹')),t)   # exposant perdu par le PDF
    return t,tab
def brut(L):
    """Rubrique avec tableau : lignes du PDF gardées telles quelles, signalées par « ¤ » en tête."""
    M=[l.rstrip() for l in L if l!='\x0c']; m=min([len(l)-len(l.lstrip()) for l in M if l.strip()] or [0])
    return '¤'+re.sub(r'\n{3,}','\n\n','\n'.join(l[m:] for l in M)).strip('\n')
def rcps(pdf):
    L=lignes(pdf); S=[re.sub(r'\s+','',sa(l)) for l in L]   # titres comparés sans accents ni espaces
    fin=next((i for i,s in enumerate(S) if re.match(r'ANNEXEIII?$',s)),None)
    if fin is None: return None
    deb=[i for i,s in enumerate(S[:fin]) if re.match(r'(1\.?)?DENOMINATIONDUMEDICAMENT$',s)]
    R=[]
    for a,b in zip(deb,deb[1:]+[fin]):
        def pos(rx,d=a): return next((i for i in range(d,b) if re.match(rx,S[i])),None)
        c=pos(r'(2\.?)?COMPOSITIONQUAL'); x=[pos(r'6\.3\.?DUREE'),pos(r'6\.4\.?PRECAUTION'),pos(r'6\.5\.?[A-Z]') or pos(r'6\.6\.?[A-Z]')]
        if c is None or None in x or not x[0]<x[1]<x[2]: R.append(dict(noms=None,erreur=[c,x])); continue
        d,t1=recoller(L[x[0]+1:x[1]]); p,t2=recoller(L[x[1]+1:x[2]])
        if t1: d=brut(L[x[0]+1:x[1]])
        if t2: p=brut(L[x[1]+1:x[2]])
        d=re.sub(r'^Durée de conservation\n','',d); p=re.sub(r'^conservation\n','',p)
        m=pos(r'10\.?DATEDEMISE'); e,_=recoller(L[m+1:min(b,m+12)]) if m else ('',0)
        k=re.search(r'\d{1,2}[ /.]?(\w+|\d\d)[ /.]\d{4}|\d\d/\d{4}',e)
        R.append(dict(noms=[l[:200] for l in L[a+1:c] if l.strip() and l!='\x0c'],d=d,p=p,tab=t1 or t2,date=k[0] if k else ''))
    return R
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    P=[p for p in sorted((I/'ema').glob('*_fr.pdf')) if p.stat().st_size>1000]
    J=I/'ema-rcp.json'; O=json.loads(J.read_text()) if J.exists() and '--tout' not in sys.argv else {}
    a=J.stat().st_mtime if O else 0; N=[p for p in P if p.name not in O or p.stat().st_mtime>a]   # nouveaux ou modifiés
    with ProcessPoolExecutor(4) as ex:
        for p,r in zip(N,ex.map(rcps,N)): O[p.name]=r
    J.write_text(json.dumps(O,ensure_ascii=False))
    print(len(O),'PDF ;',sum(len(r or []) for r in O.values()),'RCP ; illisibles',[k for k,r in O.items() if not r or any('erreur' in x for x in r)],'; avec tableau',sum(x.get('tab',False) for r in O.values() for x in r or []))
