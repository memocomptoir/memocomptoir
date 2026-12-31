"""Écrasables : liste OMéDIT + base publique vers donnees-ecrasables.js et ecrasables-a-tester.html.
Lancer : python3 construire.py [--page pour refaire la page sans relire les sources]. Ne touche pas au site.
Règles de rapprochement : celles du Plan de prise, importées de plan-de-prise/sources/commun.py (une seule version)."""
import base64, datetime, gzip, json, re, sys, zoneinfo
from pathlib import Path
R = Path(__file__).resolve().parent.parent; I = R / "ecrasables"; SITE = R / "memo-comptoir/site"; B = R / "memo-comptoir/conservation-rcp/sources"
BDPM, CONTROLE, OUTIL = "30/11/2026", "30/12/2026", "30/12/2026"
T = lambda p: p.read_text(encoding="utf-8")

def donnees():
    sys.path.insert(0, str(R / "plan-de-prise/sources"))
    from collections import defaultdict
    from commun import N, omedit, compositions, lire, rapprocher, forme, marque_citee
    O = omedit(I / "sources/omedit.xlsx"); idx = defaultdict(list)
    for o in O: idx[o["subs"]].append(o)
    def val(x):
        if isinstance(x, (datetime.datetime, datetime.date)): return x.strftime("%d/%m/%Y")
        return re.sub(r"[ \t]+", " ", str(x)).strip() if x not in (None, "") else ""
    col = dict(l=0, f=1, g=5, m=6, s=7, a=8, j=9, c=10, alt=11, i=12, n=13, d=14)
    L = [{k: val(o["brut"][c]) for k, c in col.items() if val(o["brut"][c])} for o in O]; rang = {o["ligne"]: i for i, o in enumerate(O)}
    comp = compositions(B / "CIS_COMPO_bdpm.txt"); subs, P, vus = {}, [], set()
    S = [s for s in lire(B / "CIS_bdpm.txt") if s[6].startswith("Comm") and "orale" in s[3] and "hom" not in s[5].lower()]
    S.sort(key=lambda s: ("import" in s[5], s[0]))
    for s in S:
        nom = re.sub(r"\s+", " ", s[1]).strip()
        if nom in vus: continue
        vus.add(nom); r = rapprocher(s, comp, O, idx)
        sb = " + ".join(sorted({x.capitalize() for v in comp.get(s[0], {}).values() for x in (v.get("ST") or v.get("FT") or v.get("SA") or [])}))[:160]
        # 0 : forme non couverte par la liste ; 1 : pas de ligne pour ce dosage et cette forme ; sinon liste des lignes
        P.append([nom, int(s[0]), subs.setdefault(sb, len(subs)), 0 if r is None else [rang[o["ligne"]] for o, _ in r] or 1, int(bool(r and r[0][1]))])
    P.sort(key=lambda p: N(p[0]))
    d = [datetime.datetime.strptime(x["d"], "%d/%m/%Y") for x in L]
    out = dict(v=dict(bdpm=BDPM, omedit=max(d).strftime("%d/%m/%Y"), lu=CONTROLE, outil=OUTIL), s=list(subs), o=L, p=P)
    js = "const ECRASABLES=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n"
    (I / "donnees-ecrasables.js").write_text(js, encoding="utf-8")
    lies = {i for p in P if isinstance(p[3], list) for i in p[3]}
    print(len(L), "lignes, dont", len(L) - len(lies), "sans produit rapproché ;", len(P), "produits oraux :", sum(isinstance(p[3], list) for p in P), "rapprochés,",
          sum(p[3] == 1 for p in P), "sans ligne,", sum(p[3] == 0 for p in P), "forme non couverte ;", len(gzip.compress(js.encode())) // 1024, "Ko compressés")

def page():
    sys.path.insert(0, str(R / "memo-comptoir"))
    from sources_outils import section, panneau
    v = json.loads(re.search(r'"v":(\{.*?\})', T(I / "donnees-ecrasables.js"))[1])
    css = T(SITE / "style.css")
    css = re.sub(r"url\((polices/[^)]+)\)", lambda m: "url(data:font/woff2;base64," + base64.b64encode((SITE / m[1]).read_bytes()).decode() + ")", css)
    # tant que le style commun n'a pas été réduit, la page de test applique l'échelle -20 %
    if "font:1.1875rem" in css:
        css += "\nbody{font-size:.95rem}.marque{font-size:1.2rem}.marque svg{width:36px;height:36px}h1{font-size:clamp(1.5rem,4vw,2.2rem)}.maj{font-size:.85rem}"
    h = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Paris"))
    logo = re.search(r'<a class="marque".*?</a>', T(SITE / "index.html"), re.S)[0].replace('href="index.html"', 'href="#"')
    corps = T(I / "corps.html").replace("<!--dates-->", f'<p class="maj">Outil mis à jour le {OUTIL} · Sources vérifiées le {CONTROLE}</p>')
    sc = lambda f: "<script>" + T(I / f).replace("</script", "<\\/script") + "</script>"
    (I / "ecrasables-a-tester.html").write_text(panneau(f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>Écrasables (test) | Mémo Comptoir</title><style>{css}</style><style>{T(I / 'ecrasables.css')}</style></head>
<body><p class="version">Version de test du {h:%d/%m/%Y}, {h.hour} h {h:%M}. À ne pas diffuser.</p>
<header>{logo}</header><main>{corps}
{sc('donnees-ecrasables.js')}{sc('ecrasables.js')}</main></body></html>""", section("ecrasables", **v), "ecrasables"), encoding="utf-8")

if "--page" not in sys.argv: donnees()
page()
