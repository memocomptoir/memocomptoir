#!/usr/bin/env python3
"""Outil Conservation : lit les quatre PDF des HUG et la base publique (dossier sources/),
et écrit donnees-conservation.js et controle-correspondances.csv.
Rien n'est corrigé dans la source : les anomalies sont signalées par NOTES."""
import csv, json, re, sys, unicodedata, collections
from pathlib import Path
import pdfplumber
ICI = Path(__file__).parent; S = ICI / "sources"
DATES = {"f": "12/02/2025", "l": "18/08/2026", "t": "31/08/2022", "p": "10/08/2026"}
BDPM_DATE = "30/11/2026"; CONTROLE = "30/12/2026"

def n(s):
    s = "".join(c for c in unicodedata.normalize("NFKD", s.lower().replace("µ", "u").replace("œ", "oe")) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", s).strip()
def net(c, lignes=False):
    c = (c or "").strip()
    return re.sub(r"[ \t]+", " ", c) if lignes else re.sub(r"\s+", " ", c)
def tables(f):
    with pdfplumber.open(S / f) as p:
        for i, pg in enumerate(p.pages, 1):
            for t in pg.extract_tables():
                for r in t: yield i, r

# ─── 1. Lecture des tableaux ───
L = []
for p, r in tables("frigo_contenu"):
    if 2 <= p <= 9 and len(r) == 4 and net(r[0]) not in ("", "Spécialité"):
        L.append(dict(s="f", p=p, n=net(r[0]), d=net(r[1]), a=net(r[2], 1), b=net(r[3], 1)))
DOSE = re.compile(r"^[\d.,' /]+ ?(mg|mcg|g|UI|mL|%)[/ \d.mLgUI%]*$")
for p, r in tables("conservation_liquides_oraux"):
    if p > 1 and len(r) >= 12 and net(r[0]) and "Nom sp" not in r[0]:
        l = [x.strip() for x in r[0].split("\n") if x.strip()]; j = 1
        while j < len(l) and DOSE.match(l[j]): j += 1
        c = [net(x) for x in r[1:] if net(x)]
        k = dict(s="l", p=p, n=" ".join(l[:j]), d=" ".join(l[j:]), c=c[0], a=c[1], t=c[2], x=" ".join(c[3:]))
        assert k["c"] in ("C", "SC") and k["t"] in ("Temp. ambiante", "Temp. Ambiante", "Frigo"), k
        if k["n"].startswith("Supradyn"): k["d"] = "vitamines A, B1, B2, B5, B6, C, D, E"  # indices en exposant dans le PDF
        L.append(k)
for p, r in tables("conservation_formes_topiques"):
    nom = net(r[1]) or net(r[0])
    if nom and "Nom de" not in nom:
        c = [net(x) for x in r[2:] if net(x)]
        L.append(dict(s="t", p=p, n=nom, c=c[0], a=" ".join(c[1:])))
for nom, d, a, x in (("Metamucil regular pdre orale 336g", "psyllium", "12 mois", "Abri de l’humidité"),
                     ("Resonium A pdre orale 454g", "colestyramine", "3 mois", "Abri de l’humidité"),
                     ("Pevaryl pdre 1% 30 g", "éconazole", "12 mois", "Abri de l’humidité"),
                     ("Talcum PhEur pdre 80g", "talc", "12 mois (Neonat : 2 mois)", "Abri de l’humidité. Ne pas utiliser dans l’incubateur")):
    L.append(dict(s="p", p=1, n=nom, d=d, a=a, t="Temp. ambiante", x=x))
nb = collections.Counter(k["s"] for k in L)
assert dict(nb) == {"f": 283, "l": 196, "t": 70, "p": 4}, nb   # à revoir si les HUG publient une nouvelle version
NOTES = {"Resonium A": "Les HUG écrivent « colestyramine ». La substance active de Resonium A est le polystyrène sulfonate de sodium.",
         "Budénoside Golaz": "Les HUG écrivent « budénoside ». Aucune substance de ce nom dans la base française : sans doute le budésonide.",
         "Spersadex": "Ce délai est donné après la première utilisation du flacon.",
         "Veraseal": "Ces délais sont donnés après décongélation."}
for k in L:
    for q, v in NOTES.items():
        if k["n"].startswith(q): k["note"] = v

# ─── 2. Base publique ───
cis = [l.rstrip("\r\n").split("\t") for l in open(S / "CIS_bdpm.txt", encoding="cp1252")]
FR = {x[0]: dict(cis=x[0], nom=re.sub(r"\s+", " ", x[1]).strip(), forme=x[2], voie=x[3]) for x in cis
      if x[6] == "Commercialisée" and "homéo" not in (x[5] + x[4]).lower()}
SELS = set("de d du des l la le et chlorhydrate dichlorhydrate bromhydrate sulfate sodique sodium potassique calcique acetate maleate tartrate mesilate mesylate besilate fumarate hemifumarate citrate phosphate valerate dipropionate propionate succinate monohydrate dihydrate trihydrate trihydratee anhydre hydrate hydratee base sesquihydrate hemihydrate decanoate palmitate trometamol lactate nitrate bitartrate monohydratee dihydratee racemique micronise micronisee tosilate arginine lysine erbumine disodique disodium pamoate embonate axetil proxetil medoxomil pivoxil".split())
def racine(s):
    t = [w for w in n(re.sub(r"\([^)]*\)", " ", s)).split() if w not in SELS]
    return " ".join(sorted(t)) or n(s)
comp = collections.defaultdict(dict)
for l in open(S / "CIS_COMPO_bdpm.txt", encoding="cp1252"):
    x = l.rstrip("\r\n").split("\t")
    if x[0] in FR: comp[x[0]].setdefault(x[7].strip() if len(x) > 7 else "", {})[x[6]] = x[3]
for c, f in FR.items():
    ns = {(v.get("FT") or v.get("SA") or "").strip() for v in comp[c].values()} - {""}
    f["mol"] = tuple(sorted({racine(q) for q in ns})); f["sub"] = " + ".join(sorted(ns)).lower()
    m = n(f["forme"] + " " + f["nom"])
    f["cat"] = next((k for k, w in (
        ("oph", "collyre|ophtalm"), ("inh", "inhal|nebulis"), ("nas", "nasal"), ("rec", "suppos|rectal[^e]*$"), ("vag", "ovule|vaginal"),
        ("liq", "buvable|sirop|suspension orale"), ("inj", "injectable|perfusion|parenteral|intravesical|stylo prerempli"),
        ("tra", "transderm"), ("sol", "comprime|gelule|capsule|pastille|granule|gomme|film oro|lyophilisat oral"),
        ("cut", "creme|pommade|gel|vernis|lotion|cutan|application|emulsion|mousse|shamp|pulveris|pate")) if re.search(w, m)), "aut")
def marque(nom):
    return re.split(r"\s\(?\d|,", nom)[0].strip()

# ─── 3. Rapprochement ───
FORMES = set("ser fiol amp stylo cpr comprimes caps cap gtt gttes gouttes goutte gtte patch spray pom creme sirop susp sol orale oral oraux gel cartouche seringue seringues supp suppositoires pdre poudre ov inj pate lot vernis collyre shamp sec pen flexpen solostar flextouch conc perf opht auto inhal concentre solution tts aerosol doseur sylo nasale buv sans ultra".split())
# noms différents en France : les 9 correspondances utilisées ont été validées par le pharmacien du projet le 30/12/2026
AUTRE_NOM = {"fucidin": "fucidine", "ventolin": "ventoline", "sandostatin": "sandostatine", "sandimmun neoral": "neoral",
             "genotropin": "genotonorm", "recormon ps": "neorecormon", "boostrix polio": "boostrixtetra", "l thyroxin": "l thyroxine serb",
             "vaccin rabique merieux": "vaccin rabique pasteur", "xylocain": "xylocaine", "theralene": "theralene"}
# début de nom commun, contrôlé un par un
DEBUT = {"actilyse cathflo": "actilyse", "comirnaty xbb": "comirnaty", "comirnaty kids": "comirnaty", "encepur n": "encepur",
         "hbvaxpro dialyse": "hbvaxpro", "fiasp": "fiasp", "toujeo": "toujeo", "phytotux lehning": "phytotux", "retrovir azt": "retrovir",
         "rotarix liquid": "rotarix", "xarelto junior": "xarelto", "flagyl sanofi": "flagyl", "infanrix hexa": "infanrix hexa",
         "prevenar": "prevenar 13", "tuberculine ppd": "tuberculine ppd", "lhrh": "lhrh ferring", "herceptin sous cutane": "herceptin",
         "mabthera sous cutane": "mabthera", "glucagen hypo kit": "glucagen", "gonal f": "gonal f", "engerix": "engerix b",
         "sandostatin lar": "sandostatine l p", "x prep": "x prep", "apidra": "apidra", "pneumovax": "pneumovax"}
# jamais rapprochés : laboratoire non précisé, ou produit réellement différent
JAMAIS = ("Atracurium amp", "Vincristine fiol", "Voriconazole susp", "Thalidomide", "BCG fiol", "Doxorubicine Sandoz", "Priorix Tetra",
          "Vaxigrip Tetra", "Infanrix DTPa", "Vitamine A Blache", "Zinc pâte", "Risperdal Consta", "Carnitene", "Bepanthen Med")
HOP = re.compile(r"\bHUG\b|CHUV|Bichsel|Bahnhof")
def cats_hug(k):
    m = " " + n(k["n"]) + " "
    if k["s"] == "l": return {"liq"}
    if re.search(r" (cpr|comprimes|caps) ", m): return {"sol"}
    if "amp gttes nasales" in m: return {"inj", "nas"}
    if re.search(r" (gttes opht|gtt opht|collyre|pom opht) ", m): return {"oph"}
    if re.search(r" (spray|pom nasale) ", m) and k["s"] != "t" or "pom nasale" in m: return {"nas"}
    if re.search(r" (patch) ", m): return {"tra"}
    if re.search(r" (gtte orale|susp orale|sirop|gouttes|pdre orale|sol buv|gel enteral) ", m): return {"liq"}
    if re.search(r" aerosol ", m): return {"inh"}
    if "suppos" in m: return {"rec"}
    if " ov " in m: return {"vag"}
    if re.search(r" (tobi|cayston|pulmozyme) ", m): return {"inh"}
    if k["s"] == "p" and "pevaryl" in m or k["s"] == "t": return {"cut"}
    if re.search(r" (ser|fiol|amp|stylo|sylo|pen|flexpen|solostar|inj|seringue|seringues|cartouche|perf|fast|flextouch) ", m): return {"inj"} | ({"aut", "liq"} if re.search("curosurf|tisseel|dukoral", m) else set())
    return None      # forme non précisée par les HUG
def pres(m):
    m = " " + n(m) + " "; r = set()
    if re.search(r" (ser|seringue|seringues) ", m): r.add("ser")
    if re.search(r" (stylo|stylos|sylo|pen|flexpen|solostar|flextouch|kwikpen|doublestar) ", m): r.add("sty")
    if re.search(r" (cartouche|penfill|pumpcart) ", m): r.add("car")
    if re.search(r" (fiol|flacon|perf|diluer|poudre|amp|ampoule|ampoules) ", m): r.add("fla")
    return r
TOP = ("creme", "pommade", "gel", "vernis", "lotion", "poudre", "solution", "pulverisation")
def forme_top(m, hug):
    m = n(m)
    if hug: m = re.sub(r"\bpom\b", "pommade", re.sub(r"\blot\b", "lotion", re.sub(r"\bpdre\b", "poudre", re.sub(r"\bspray\b", "pulverisation", re.sub(r"\bsol\b", "solution", m)))))
    return next((t for t in TOP if re.search(rf"\b{t}\b", m)), "")
def doses(t, hug):
    """Concentrations en mg/mL (ou UI/mL, ou %) écrites dans un nom ; ensemble vide si rien n'est écrit."""
    t = t.replace("'", "").replace("’", "").replace("µg", "mcg").replace("microgrammes", "mcg").replace("microgramme", "mcg").replace("gramme", "g")
    t = re.sub(r"(?<=\d) (?=000)", "", t); t = re.sub(r"(?<=\d),(?=\d)", ".", t); r = set()
    for a, u in re.findall(r"([\d.]+) ?(%|POUR CENT)", t): r.add(("mg", round(float(a) * 10, 4)))
    q = {"mg": 1, "mcg": .001, "g": 1000}
    m = re.search(r"\(([\d.]+) mg \+ ([\d.]+) mg\)/ml", t, re.I)
    if m: return {("mg", float(m[1]))}
    for a, u, b in re.findall(r"([\d.]+) ?(mg|mcg|g|UI) ?/ ?([\d.]*) ?(?:ml|g)\b", t, re.I):
        v = float(a) * q.get(u.lower(), 1) / float(b or 1); r.add(("ui" if u.upper() == "UI" else "mg", round(v, 4)))
        if hug == "t": r = {(x, round(y * (1000 if x == "mg" and u.lower() == "mcg" else 1), 4)) for x, y in r}
    return r
def cherche(b):
    return [f for f in FR.values() if n(f["nom"]) == b or n(f["nom"]).startswith(b + " ")]
for k in L:
    k["m"] = []; k["hop"] = bool(HOP.search(k["n"]))
    if k["hop"] or k["n"].startswith(JAMAIS): continue
    w = []
    for x in n(k["n"]).split():
        if x in FORMES or re.match(r"\d", x): break
        w.append(x)
    b = " ".join(w)
    if "sous-cutané" in k["n"]: b += " sous cutane"
    if "Hypo-Kit" in k["n"]: b += " hypo kit"
    if k["n"].startswith("Sandostatin LAR"): b = "sandostatin lar"
    k["autre"] = b in AUTRE_NOM and AUTRE_NOM[b] != b
    k["bfr"] = AUTRE_NOM.get(b) or DEBUT.get(b) or b; k["cle"] = k["bfr"].split(" ")[0] if len(k["bfr"].split(" ")[0]) > 2 else k["bfr"]
    hc, hp = cats_hug(k), pres(k["n"])
    for f in cherche(k["bfr"]) if k["bfr"] else []:
        nf = n(f["nom"])
        if hc and f["cat"] not in hc or not hc and f["cat"] in ("sol", "liq"): continue
        if "naphazoline" in nf: continue
        if k["s"] != "f" and re.search(r"unidose|sachet|ampoule|uretral|recipient", nf): continue
        if k["s"] == "t" and ("nasal" in n(k["n"])) != ("nasal" in nf): continue
        if k["n"].startswith("Sandostatin amp") and " l p " in nf: continue
        R = []; ecart = 0
        if k["autre"]: R.append("nom")
        if k["s"] == "f":
            fp = pres(f["nom"] + " " + f["forme"])
            if hc is None: R.append("fnp")
            elif hp and fp and not hp & fp: R.append("pre"); ecart = 1
            if k["n"] == "Enbrel fiol" and "poudre" in nf: R.append("pre"); ecart = 1   # la ligne « fiol sec » est la plus proche
            if "sous-cutané" in k["n"] and "diluer" in nf or (k["n"] in ("Herceptin fiol", "MabThera fiol") and "diluer" not in nf): R.append("voi"); ecart = 1
            if k["n"].startswith("Comirnaty"): R.append("var")
            R.append("dnp")
        else:
            if k["s"] == "t" or "Pevaryl" in k["n"]:
                if forme_top(k["n"], 1) != forme_top(f["nom"] + " " + f["forme"], 0): R.append("for"); ecart = 1
            h, g = doses(k["n"] + (" " + k["d"] if k["n"].startswith("Kaletra") else ""), k["s"]), doses(f["nom"], k["s"])
            if not h or not g: R.append("dni")
            elif not any(u == v and abs(x - y) <= .01 * x for u, x in h for v, y in g): R.append("dif"); ecart = 1
        k["m"].append([f["cis"], "v" if set(R) - {"nom"} else "m", R, ecart])
# un produit français n'est rattaché qu'à la ligne des HUG la plus proche, quand il y en a une sans écart
par = collections.defaultdict(list)
for k in L:
    for m in k["m"]: par[k["s"] in "tp" or k["s"], m[0]].append(m)
for k in L:
    k["m"] = [m[:3] for m in k["m"] if not (m[3] and any(not q[3] for q in par[k["s"] in "tp" or k["s"], m[0]]))]

# ─── 4. Molécules : pour présenter à part les autres marques ───
MOLS = {}                                  # tuple de racines -> indice
def idx(t): return MOLS.setdefault(t, len(MOLS))
connues = collections.Counter(f["mol"] for f in FR.values() if f["mol"])
simples = {t[0]: t for t in connues if len(t) == 1}
def par_dci(d):
    if not d or re.search(r"vaccin|immunoglob|\bIg|insuline$|vitamine|multi|facteur|colle|extrait|baume|BCG", d): return None
    d = {"voriconazol": "voriconazole", "budénoside": "budésonide", "octogog alpha": "octocog alfa", "octogog alfa": "octocog alfa"}.get(d.lower(), d)
    ps = [racine(re.sub(r"\([^)]*\)|[\d.,']+ ?(mg|mL)[/ mL\d]*", " ", q)) for q in re.split(r"\+|,|/| et ", d) if q.strip()]
    ps = [q for q in ps if q]; t = tuple(sorted(ps))
    if t in connues: return t
    if len(ps) == 1:
        c = [s for s in simples if s.replace(" ", "") == ps[0].replace(" ", "") or s.split() and ps[0] in s.split() and len(ps[0]) > 6]
        if len(set(c)) == 1: return simples[c[0]]
    return None
nonres = []
for k in L:
    t = collections.Counter(FR[c]["mol"] for c, _, _ in k["m"] if FR[c]["mol"])
    k["mol"] = t.most_common(1)[0][0] if t else (None if k["s"] == "t" else par_dci(k["d"]))
    if "Resonium" in k["n"]: k["mol"] = simples.get(racine("POLYSTYRÈNE SULFONATE DE SODIUM"))
    if not k["mol"] and k["s"] != "t" and not k["hop"]: nonres.append(f'{k["n"]} [{k["d"]}]')

# ─── 5. Écriture ───
utiles = {c for k in L for c, _, _ in k["m"]}
gard = [f for f in FR.values() if f["cis"] in utiles or f["cat"] != "sol" and f["mol"]]
gard.sort(key=lambda f: n(f["nom"])); pos = {f["cis"]: i for i, f in enumerate(gard)}
subs = {}
for f in gard: subs.setdefault(idx(f["mol"]), f["sub"])
rows = []
for k in L:
    if k["hop"]: continue                  # préparations hospitalières suisses, exclues (spécification)
    o = {q: k[q] for q in ("s", "p", "n", "d", "a", "b", "c", "t", "x", "note") if k.get(q)}
    if k["mol"] is not None: o["k"] = idx(k["mol"]); subs.setdefault(o["k"], (k.get("d") or "").lower())
    if k["m"]: o["m"] = [[pos[c], l, r] for c, l, r in k["m"]]
    rows.append(o)
D = dict(dates=DATES, bdpm=BDPM_DATE, controle=CONTROLE, lignes=rows,
         mol=[subs.get(i, "") for i in range(len(MOLS))], fr=[[int(f["cis"]), f["nom"], idx(f["mol"])] for f in gard])
(ICI / "out/donnees-conservation.js").write_text("const CONSERVATION = " + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
RAIS = dict(nom="nom français différent", pre="présentation différente", fnp="forme non précisée par les HUG", voi="voie différente", var="variante différente",
            dnp="dosage non précisé par les HUG", dni="dosage non comparable", dif="dosage différent", **{"for": "forme différente"})
with open(ICI / "out/controle-correspondances.csv", "w", newline="", encoding="utf-8-sig") as h:
    w = csv.writer(h, delimiter=";"); w.writerow(["Tableau", "Page", "Nom HUG", "Molécule HUG", "Niveau", "Motifs", "Spécialité française", "Code CIS"])
    for k in L:
        for c, l, r in k["m"]: w.writerow([dict(f="Frigo", l="Liquides", t="Topiques", p="Poudres")[k["s"]], k["p"], k["n"], k.get("d", ""), "Même produit" if l == "m" else "À vérifier", ", ".join(RAIS[q] for q in r), FR[c]["nom"], c])
if __name__ == "__main__":
    for s in "fltp":
        q = [k for k in L if k["s"] == s and not k["hop"]]
        print(s, len(q), "rapprochées", sum(bool(k["m"]) for k in q), "même produit", sum(any(m[1] == "m" for m in k["m"]) for k in q))
    print("fr", len(gard), "mol", len(MOLS), "octets", (ICI / "out/donnees-conservation.js").stat().st_size)
    print("sans molécule:", len(nonres), nonres)
    if "-v" in sys.argv:
        for k in L:
            if k["s"] != "f" or any(set(r) - {"dnp"} for _, _, r in k["m"]):
                if k["m"]: print(k["s"], k["n"], "=>", " | ".join(f'{l}{",".join(r)}:{FR[c]["nom"][:60]}' for c, l, r in k["m"][:6]))
