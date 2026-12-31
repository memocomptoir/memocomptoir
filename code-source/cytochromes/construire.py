"""Cytochromes : extraction-2020.json (carte des HUG) + base publique vers donnees-cytochromes.js et cytochromes-a-tester.html.
Lancer : python3 -I construire.py. Ne touche pas au site."""
import base64, collections, datetime, json, re, unicodedata, zoneinfo
from pathlib import Path
I = Path(__file__).resolve().parent; M = I.parent / "memo-comptoir"; S = M / "conservation-rcp/sources"
BDPM, CONTROLE = "30/11/2026", "30/12/2026"
C = ["1A2", "2B6", "2C8", "2C9", "2C19", "2D6", "2E1", "3A4/5", "Pgp"]
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKD", s.lower().replace("œ", "oe")).encode("ascii", "ignore").decode()).strip()
# nom de la carte -> nom français : les 8 correspondances soumises au responsable du site, plus les variantes d'écriture internes à la carte
FR = {"bupropion": "bupropione", "chlorphéniramine": "chlorphénamine", "cobisistat": "cobicistat", "cortisol": "hydrocortisone", "glicazide": "gliclazide",
      "mifépristone (RU486)": "mifépristone", "tipranavir (avec ritonavir)": "tipranavir", "trimethoprim": "triméthoprime",
      "sulphamethoxazole": "sulfaméthoxazole", "ecstasy": "ecstasy (MDMA)", "erythromycine": "érythromycine", "carvedilol": "carvédilol", "metoclopramide": "métoclopramide",
      "grapefruit, orange de Séville": "pamplemousse, orange de Séville"}
MOTS = {"pamplemousse, orange de Séville": "grapefruit orange amère", "THC": "cannabis tétrahydrocannabinol", "chardon marie (silibinine)": "silymarine", "éthanol": "alcool",
        "tabac (goudrons)": "tabagisme cigarette fumée", "ecstasy (MDMA)": "", "millepertuis": "hypericum"}
mol = {}
for r in json.loads((I / "extraction-2020.json").read_text()):
    nom = FR.get(r["nom"], r["nom"]); m = mol.setdefault(norm(nom), {"n": nom, "c": [], "v": {}})
    if r["nom"] != nom and r["nom"] not in m["c"]: m["c"].append(r["nom"])
    k = r["role"][:3]; assert k not in m["v"], nom
    m["v"][k] = [(3 if "!" in x else 1) * (0 if not x else 1) + (1 if x.startswith("fort") else 0) if x else 0 for x in (r["cyp"].get(c, "") for c in C)]
    # 0 vide, 1 mineur ou modéré, 2 majeur ou puissant, 3 mineur + métabolite actif, 4 majeur + métabolite actif
for k, m in mol.items():
    if MOTS.get(m["n"]): m["s"] = MOTS[m["n"]]
carte = dict(mol)
# Substances de la base publique
cis = {}
for l in open(S / "CIS_bdpm.txt", encoding="cp1252"):
    a = l.rstrip("\n").split("\t")
    if a[6].startswith("Commercialis") and "homéo" not in a[5]: cis[a[0]] = a
comp = collections.defaultdict(lambda: collections.defaultdict(dict))
for l in open(S / "CIS_COMPO_bdpm.txt", encoding="cp1252"):
    a = l.rstrip("\n").split("\t")
    if "HOMÉOPATHIQUE" in a[3].upper(): cis.pop(a[0], None)
    if a[0] in cis: comp[a[0]][a[7].strip()].setdefault(a[6].strip(), a[3].strip())
LOCALES = {"cutanée", "ophtalmique", "nasale", "auriculaire", "vaginale", "gingivale", "dentaire", "buccogingivale", "épilésionnelle", "urétrale"}
# Esters que l'on ne rattache pas : la carte ne nomme que le cortisol
SANS = {norm(x) for x in ("ACÉPONATE D'HYDROCORTISONE", "HYDROCORTISONE (BUTYRATE D')", "HYDROCORTISONE (ACÉPONATE D')", "BUTYRATE D'HYDROCORTISONE")}
# Sels dont le nom diffère de celui de l'acide
SELS = {norm(a): norm(b) for a, b in (("VALPROATE DE SODIUM", "acide valproïque"), ("SODIUM (VALPROATE DE)", "acide valproïque"), ("FUSIDATE DE SODIUM", "acide fusidique"), ("FUSIDIQUE (ACIDE)", "acide fusidique"))}
journal = collections.defaultdict(set)
def trouver(s):
    n = norm(s)
    if n in SANS: return None
    if n in SELS: return SELS[n]
    if n in carte: return n
    h = [k for k in carte if re.search(r"\b" + re.escape(k) + r"\b", n)]
    if n.startswith("extrait") and "chardon marie" in n: h = [norm("chardon marie (silibinine)")]
    return max(h, key=len) if h else None
def molecule(subst):                     # {nature: nom} -> clé ; la forme FT (sans le sel) est préférée
    for nature in ("FT", "SA"):
        if nature in subst and (k := trouver(subst[nature])): journal[k].add(subst[nature]); return k
    nom = subst.get("FT") or subst.get("SA") or next(iter(subst.values())); k = norm(nom)
    mol.setdefault(k, {"n": nom.lower(), "c": [], "v": {}}); return k
G = {}
for c, a in cis.items():
    ks = tuple(sorted({molecule(s) for s in comp[c].values()}))
    if not ks: continue
    nom = re.split(r"\s\(?\d|,", a[1])[0].strip(); g = G.setdefault((nom, ks), {"cis": c, "nb": 0, "loc": 0}); g["nb"] += 1
    g["loc"] += set(v.strip() for v in a[3].split(";")) <= LOCALES
cles = list(mol); idx = {k: i for i, k in enumerate(cles)}
data = {"cyp": C, "bdpm": BDPM, "controle": CONTROLE, "mol": [{k: v for k, v in mol[x].items() if v} for x in cles],
        "fr": [[n, [idx[k] for k in ks], g["cis"], g["nb"], 0 if not g["loc"] else 1 if g["loc"] == g["nb"] else 2] for (n, ks), g in sorted(G.items())]}
js = "const CYTOCHROMES=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"
(I / "donnees-cytochromes.js").write_text(js, encoding="utf-8")
(I / "controle-correspondances.csv").write_text("﻿nom affiché;nom(s) sur la carte;substances rattachées dans la base publique\n" + "\n".join(
    f"{m['n']};{' / '.join(m['c']) or m['n']};{' | '.join(sorted(journal.get(k, ()))) or 'aucune'}" for k, m in sorted(carte.items())), encoding="utf-8")
# Page de test en un seul fichier
import sys as _s; _s.path.insert(0, str(M))
from sources_outils import section, panneau
T = lambda p: p.read_text(encoding="utf-8"); site = M / "site"
css = re.sub(r"url\((polices/[^)]+)\)", lambda m: "url(data:font/woff2;base64," + base64.b64encode((site / m[1]).read_bytes()).decode() + ")", T(site / "style.css"))
h = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Paris"))
logo = re.search(r'<a class="marque".*?</a>', T(site / "index.html"), re.S)[0].replace('href="index.html"', 'href="#"')
page = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>Cytochromes (test) | Mémo Comptoir</title><style>{css}</style><style>{T(I / 'cytochromes.css')}</style></head>
<body><p class="version">Version de test du {h:%d/%m/%Y}, {h.hour} h {h:%M}. À ne pas diffuser.</p>
<header>{logo}</header><main>{T(I / 'corps.html').replace('<!--dates-->', f'<p class="maj">Outil mis à jour le {h:%d/%m/%Y} · Sources vérifiées le {CONTROLE}</p>')}
<script>{js.replace('</script', '<\\/script')}</script><script>{T(I / 'cytochromes.js')}</script></main></body></html>"""
page = panneau(page, section("cytochromes", controle=CONTROLE, bdpm=BDPM), "cytochromes")
(I / "cytochromes-a-tester.html").write_text(page, encoding="utf-8")
print("molécules carte", len(carte), "| rattachées à une spécialité", len(journal), "| autres substances", len(mol) - len(carte), "| marques", len(data["fr"]), "| page Ko", len(page.encode()) // 1024)
