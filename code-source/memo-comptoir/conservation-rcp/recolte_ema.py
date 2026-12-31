"""Télécharge ema/<nom>.pdf (RCP européens, version française) et note leur empreinte. Un à la fois, reprise possible.
--verifier : relit seulement les PDF modifiés (en-tête ETag). Les anciens PDF ne sont pas nécessaires :
ema-empreintes.json et ema-rcp.json suffisent. Lancer ensuite extraire_ema.py, qui ne traite que les PDF reçus."""
import json,re,time,sys,urllib.request,urllib.error
from pathlib import Path
I=Path(__file__).parent; (I/'ema').mkdir(exist_ok=True); J=I/'ema-empreintes.json'
E=json.loads(J.read_text()) if J.exists() else {}
def urls():
    S=set()
    for q in (I/'rcp').glob('*.html'):
        h=q.read_text('utf-8','replace')
        if 'RcpDureeConservation' in h: continue
        S|=set(re.findall(r'https?://www\.ema\.europa\.eu/[^"\s]+\.pdf',h))
    return S
def lire(u,etag=None):
    for e in range(6):
        try:
            r=urllib.request.Request(u,headers={'If-None-Match':etag} if etag else {})
            with urllib.request.urlopen(r,timeout=90) as f: return f.read(),f.headers['ETag'],f.headers['Last-Modified']
        except urllib.error.HTTPError as x:
            if x.code==304: return None,etag,None
            if x.code==404: return 404,None,None
            time.sleep(float(x.headers.get('retry-after') or 10)+2)
        except Exception: time.sleep(5)
    return 0,None,None
if __name__=='__main__':
    vus=set(); fin=0
    while True:
        T=sorted(urls()-vus)
        if not T:
            fin+=1
            if fin>3: break
            time.sleep(15); continue
        fin=0
        for u in T:
            vus.add(u); n=u.rsplit('/',1)[1]; p=I/'ema'/n; d=E.get(u,{})
            if p.exists() and d and '--verifier' not in sys.argv: continue
            b,et,lm=lire(u,d.get('etag') if p.exists() or '--verifier' in sys.argv else None)
            if isinstance(b,bytes) and b[:4]==b'%PDF': p.write_bytes(b); E[u]=dict(etag=et,modifie=lm); print('ok',n,len(b),flush=True)
            elif b is None: print('inchangé',n,flush=True)
            else: E[u]=dict(erreur=b if isinstance(b,int) else 'pas un PDF'); print('ERREUR',b if isinstance(b,int) else b[:20],u,flush=True)
            J.write_text(json.dumps(E,indent=0)); time.sleep(1.2)
    print('FIN',len(vus),flush=True)
