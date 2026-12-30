#!/usr/bin/env python3
"""Fabrique donnees-benzodiazepines.js puis benzodiazepines-a-tester.html (un seul fichier, essais en local).
Usage : python3 construire.py [--fiches]   (--fiches : relit les RCP sur la base publique)
Les notes viennent de notes-etoiles.csv, jamais d'ailleurs. Rien n'est écrit dans le dossier du site."""
import base64, csv, html, json, re, sys, unicodedata, urllib.request
from pathlib import Path
I = Path(__file__).resolve().parent
BD = I.parent / "memo-comptoir/conservation/sources"      # lecture seule
SITE = I.parent / "memo-comptoir/site"                     # lecture seule
MAJ, BDPM_ATTENDUE = "30/12/2026", None
# clé du CSV : (nom affiché, substance BDPM, CIS du RCP de référence, dose hors affiche, remarque)
MOL = {
 "alprazolam": ("Alprazolam", "ALPRAZOLAM", "60647049", "", ""),
 "bromazepam": ("Bromazépam", "BROMAZÉPAM", "66796142", "", "Lexomil est dosé à 6 mg : l’étoile correspond à une dose plus forte qu’un comprimé."),
 "clobazam": ("Clobazam", "CLOBAZAM", "62905911", "", ""),
 "clonazepam": ("Clonazépam", "CLONAZÉPAM", "68429141", "", ""),
 "clorazepate": ("Clorazépate dipotassique", "CLORAZÉPATE DIPOTASSIQUE", "67956742", "", "Tranxène existe en gélules de 5, 10 et 20 mg, pas de 15 mg."),
 "clotiazepam": ("Clotiazépam", "CLOTIAZÉPAM", "65558647", "", ""),
 "diazepam": ("Diazépam", "DIAZÉPAM", "60290800", "", "Le diazépam 10 mg sert de référence à l’échelle pour l’effet myorelaxant et l’anxiété psychique."),
 "estazolam": ("Estazolam", "ESTAZOLAM", "69888457", "", ""),
 "loflazepate": ("Loflazépate d’éthyle", "LOFLAZÉPATE D'ÉTHYLE", "68104411", "", ""),
 "loprazolam": ("Loprazolam", "LOPRAZOLAM", "69071035", "", "Havlane est dosé à 1 mg : l’étoile correspond à une dose plus forte qu’un comprimé."),
 "lorazepam": ("Lorazépam", "LORAZÉPAM", "67917629", "", "Le lorazépam 2,5 mg sert de référence à l’échelle pour l’anxiété somatique."),
 "lormetazepam": ("Lormétazépam", "LORMÉTAZÉPAM", "64821401", "", ""),
 "nitrazepam": ("Nitrazépam", "NITRAZÉPAM", "66205536", "", ""),
 "oxazepam": ("Oxazépam", "OXAZÉPAM", "68269975", "50 mg", ""),
 "prazepam": ("Prazépam", "PRAZÉPAM", "62949690", "20 mg", ""),
 "zolpidem": ("Zolpidem", "TARTRATE DE ZOLPIDEM", "63179285", "", ""),
 "zopiclone": ("Zopiclone", "ZOPICLONE", "68508795", "", ""),
}
APPARENTES, EPILEPSIE = {"zolpidem", "zopiclone"}, {"clonazepam", "clobazam"}
lire = lambda f: [l.rstrip("\r\n").split("\t") for l in (BD / f).read_bytes().decode("cp1252").splitlines()]
propre = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()

def fiche(cis):
    c = I / "cache" / f"{cis}.json"
    if "--fiches" in sys.argv or not c.exists():
        t = urllib.request.urlopen(f"https://base-donnees-publique.medicaments.gouv.fr/medicament/{cis}/extrait", timeout=60).read().decode("utf-8", "replace")
        zone = re.search(r"id='4\.1\._Indications_th.rapeutiques'>.*?</p>(.*?)<p[^>]*><a name=\"RcpPosoAdmin\">", t, re.S)
        assert zone, f"{cis} : rubrique 4.1 introuvable"
        par = []
        for cl, p in re.findall(r"<p class=[\"']?(\w+)[^>]*>(.*?)</p>", zone[1], re.S):
            x = propre(p)
            if x: par.append([1 if re.match(r"[·o§\-–•]\s", x) or "Puce" in cl else 0, re.sub(r"^[·o§\-–•]\s*", "", x)])
        d = {"ind": par, "rcp": re.search(r"Mis à jour le ?: ?([\d/]+)", propre(t))[1], "base": re.search(r"mise à jour le ([\d/]+)", propre(t))[1]}
        c.parent.mkdir(exist_ok=True); c.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return json.loads(c.read_text(encoding="utf-8"))

noms = {l[0]: l for l in lire("CIS_bdpm.txt")}
comp = {}
for l in lire("CIS_COMPO_bdpm.txt"): comp.setdefault(l[0], set()).add(l[3].strip())
notes = {r["molecule"]: r for r in csv.DictReader((l for l in (I / "notes-etoiles.csv").open(encoding="utf-8") if not l.startswith("#")), delimiter=";")}
assert set(notes) == set(MOL)
AXES = ["anxiete_somatique", "anxiete_psychique", "antiepileptique", "myorelaxant", "hypnosedatif"]
out, bases = [], set()
for k, (nom, sub, ref, dose2, rem) in MOL.items():
    n = notes[k]; v = [int(n[a]) if n[a] else None for a in AXES]
    assert all(x is None or 0 <= x <= 5 for x in v)
    # voie orale, commercialisée ; toutes les substances de la fiche doivent être cette molécule (associations exclues)
    P = sorted(([c, l[1]] for c, l in noms.items() if l[6] == "Commercialisée" and "orale" in l[3]
        and sub in comp.get(c, ()) and all(s.startswith(sub[:6]) or s == sub or "ZOLPIDEM" in s and k == "zolpidem" or "LOPRAZOLAM" in s and k == "loprazolam" for s in comp[c])), key=lambda x: x[1])
    assert any(c == ref for c, _ in P), (nom, ref)
    f = fiche(ref); bases.add(f["base"])
    out.append({"k": k, "n": nom, "v": v, "d": n["dose_affiche"], "d2": dose2, "r": rem, "a": k in APPARENTES, "e": k in EPILEPSIE,
                "p": P, "ref": ref, "refn": noms[ref][1], "ind": f["ind"], "rcp": f["rcp"]})
assert len(bases) == 1, bases
D = {"maj": MAJ, "bdpm": bases.pop(), "mol": out}
(I / "donnees-benzodiazepines.js").write_text("const BENZO = " + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
for m in out: print(m["n"], m["v"], len(m["p"]), "|", sorted({re.split(r" \d|,", p[1])[0] for p in m["p"]}), "|", len(m["ind"]))

# Fichier unique pour les essais
import sys as _s; _s.path.insert(0, str(I.parent / "memo-comptoir"))
from sources_outils import section, panneau
t = lambda p: p.read_text(encoding="utf-8")
css = re.sub(r"url\((polices/[^)]+)\)", lambda m: "url(data:font/woff2;base64," + base64.b64encode((SITE / m[1]).read_bytes()).decode() + ")", t(SITE / "style.css")) + t(I / "benzodiazepines.css") + t(I / "benzodiazepines-calcul.css")
marque = re.search(r'<a class="marque"[^>]*>(.*?)</a>', t(SITE / "index.html"), re.S)[1]
js = lambda f: "<script>" + t(I / f).replace("</script", "<\\/script") + "</script>"
corps = t(I / "corps.html").replace("<!--dates-->", f'<p class="maj">Outil mis à jour le {MAJ} · Sources vérifiées le {MAJ}</p>' + t(I / "beta.html"))
(I / "benzodiazepines-a-tester.html").write_text(panneau(f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>Benzodiazépines (test) | Mémo Comptoir</title><style>{css}</style></head>
<body><header><span class="marque">{marque}</span></header><main>{corps}</main>
{js("donnees-benzodiazepines.js")}{js("benzodiazepines.js")}{js("benzodiazepines-calcul.js")}</body></html>""", section("benzodiazepines", bdpm=D["bdpm"]), "benzodiazepines"), encoding="utf-8")
