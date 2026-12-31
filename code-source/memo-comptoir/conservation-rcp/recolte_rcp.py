"""Télécharge dans rcp/ la fiche officielle (RCP et notice) de chaque produit de l'outil. Reprise possible."""
import json,time,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
I=Path(__file__).parent; t=(I/'out/donnees-conservation.js').read_text(encoding='utf-8'); D=json.loads(t[t.index('{'):t.rindex('}')+1])
(I/'rcp').mkdir(exist_ok=True)
T=[f[0] for f in D['fr'] if not (I/f'rcp/{f[0]}.html').exists()]
def go(c):
    for e in range(4):
        try:
            b=urllib.request.urlopen(f'https://base-donnees-publique.medicaments.gouv.fr/medicament/{c}/extrait',timeout=30).read()
            (I/f'rcp/{c}.html').write_bytes(b); return 1
        except Exception as x: time.sleep(2+4*e)
    print('échec',c,flush=True); return 0
d=time.time()
with ThreadPoolExecutor(5) as ex: print(sum(ex.map(go,T)),'sur',len(T),round(time.time()-d),'s')
