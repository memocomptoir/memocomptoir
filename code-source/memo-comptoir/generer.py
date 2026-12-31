#!/usr/bin/env python3
"""Génère les pages de Mémo Comptoir dans le dossier site/.
Modifier un texte ici, puis lancer : python3 generer.py
Quand un outil est prêt, retirer son entrée de ATTENTE et déposer sa page
sous le même nom de fichier : l'accueil n'a pas à changer.

python3 generer.py --ligne : écrit dans publication/ la version à mettre en ligne,
où les outils de RETENUS restent « en cours de construction »."""
import base64
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sources_outils import section  # détail des sources, une section par outil

LIGNE = "--ligne" in sys.argv
RETENUS = set()  # outils codés, à garder « en cours de construction » dans la version en ligne
SITE = Path(__file__).parent / ("publication" if LIGNE else "site")
if LIGNE:
    shutil.rmtree(SITE, ignore_errors=True)
    shutil.copytree(Path(__file__).parent / "site/polices", SITE / "polices")
    for f in ("style.css", "icone.svg"):
        shutil.copyfile(Path(__file__).parent / "site" / f, SITE / f)
# Même dessin que icone.svg, écrit ici : ce fichier peut porter des métadonnées, à ne pas recopier dans les pages
LOGO = ('<svg aria-hidden="true" viewBox="0 0 48 48">'
        '<path d="M10 4h20l8 8v24H10z" fill="#fff" stroke="#111" stroke-width="4" stroke-linejoin="round"/>'
        '<path d="M17 18h14M17 26h9" stroke="#111" stroke-width="4" stroke-linecap="round"/>'
        '<path d="M2 41h44" stroke="#111" stroke-width="6"/></svg>')

def picto(d):
    return ('<svg viewBox="0 0 96 96" aria-hidden="true" fill="none" stroke="currentColor" '
            f'stroke-width="5" stroke-linecap="round" stroke-linejoin="round">{d}</svg>')

POCHE = picto('<path d="M36 6h24M48 6v8"/><rect x="26" y="14" width="44" height="50" rx="8"/>'
              '<path d="M26 40h44M48 64v8M42 72h12v10H42zM48 82v9"/>')
SOLEIL_LUNE = picto('<circle cx="30" cy="36" r="11"/><path d="M30 12v5M30 55v5M6 36h5M49 36h5M13 19l4 4'
                    'M43 49l4 4M13 53l4-4M43 23l4-4"/><path d="M70 46a20 20 0 1 0 18 29a17 17 0 0 1-18-29z"/>')
FRIGO = picto('<rect x="24" y="6" width="48" height="78" rx="6"/><path d="M24 34h48M35 16v8M35 44v14M32 84v6M64 84v6"/>')
ETOILE = picto('<path d="M48 8l8 28 31-3-26 17 17 30-30-19-30 19 17-30L9 33l31 3z"/>')

GRILLE = picto('<path d="M12 12h72v72H12zM12 36h72M12 60h72M36 12v72M60 12v72"/><path d="M36 36h24v24H36z" fill="currentColor"/>')
MORTIER = picto('<path d="M12 46h72c0 22-14 38-36 38S12 68 12 46z"/><path d="M50 46L74 10"/><path d="M34 84h28"/>')

# fichier, nom, couleur, pictogramme, sous-titre du bouton, ce que fera l'outil
OUTILS = [
    ("perfadom.html", "Perfadom", "bleu", POCHE, "Aide à la facturation",
     "Cet outil aidera à la facturation des perfusions à domicile."),
    ("plan-de-prise.html", "Plan de prise", "ambre", SOLEIL_LUNE, "À remplir et imprimer",
     "Cet outil servira à préparer un plan de prise matin, midi, soir et coucher, puis à l’imprimer."),
    ("conservation.html", "Conservation", "vert", FRIGO, "Ouvert ou hors frigo",
     "Cet outil servira à retrouver la conservation d’un médicament après ouverture ou hors du réfrigérateur."),
    ("benzodiazepines.html", "Benzodiazépines", "brique", ETOILE, "Effets en étoile",
     "Cet outil servira à voir les effets de chaque benzodiazépine."),
    ("ecrasables.html", "Écrasables", "prune", MORTIER, "Écraser ou ouvrir",
     "Cet outil servira à vérifier si un comprimé peut être écrasé ou une gélule ouverte."),
    ("cytochromes.html", "Cytochromes", "violet", GRILLE, "Substrats, inhibiteurs",
     "Cet outil servira à voir par quels cytochromes passe un médicament, et lesquels il inhibe ou induit."),
]
# Outils annoncés « Bientôt » : bouton sur l'accueil et page « En cours de construction ».
ATTENTE = {"plan-de-prise.html"} | (RETENUS if LIGNE else set())

BETA = {"perfadom.html", "conservation.html", "benzodiazepines.html", "cytochromes.html", "ecrasables.html"} - ATTENTE  # outils en ligne, encore en bêta-test

# Dates affichées sous le titre de chaque outil en ligne et dans « Sources et mises à jour ».
# À changer à la main : outil = dernière modification publiée ; sources = dernière relecture des documents.
DATES = {
    "perfadom.html": {"outil": "31/12/2026", "sources": "31/12/2026", "reserve": "sauf le texte de la LPP sur Légifrance"},
    "conservation.html": {"outil": "30/12/2026", "sources": "30/12/2026"},
    "benzodiazepines.html": {"outil": "31/12/2026", "sources": "30/12/2026"},
    "cytochromes.html": {"outil": "30/12/2026", "sources": "30/12/2026"},
    "ecrasables.html": {"outil": "30/12/2026", "sources": "30/12/2026"},
}
def liste(noms):
    return noms[0] if len(noms) == 1 else ", ".join(noms[:-1]) + " et " + noms[-1]

def etat():
    b, a = [n for f, n, *_ in OUTILS if f in BETA], [n for f, n, *_ in OUTILS if f in ATTENTE]
    return (f"{liste(b)} {'sont ouverts' if len(b) > 1 else 'est ouvert'} en bêta-test."
            + (f" {liste(a)} {'sont' if len(a) > 1 else 'est'} en cours de construction." if a else ""))

def dates(f):
    d = DATES[f]
    reserve = f" ({d['reserve']})" if d.get("reserve") else ""
    return f'<p class="maj">Outil mis à jour le {d["outil"]} · Sources vérifiées le {d["sources"]}{reserve}</p>'

def ligne_dates(f, n):
    if f not in DATES or f in ATTENTE:
        return f'<tr><th scope="row">{n}</th><td colspan="2">En cours de construction</td></tr>'
    d = DATES[f]
    reserve = f"<br>{d['reserve']}" if d.get("reserve") else ""
    return f'<tr><th scope="row">{n}</th><td>{d["outil"]}</td><td>{d["sources"]}{reserve}</td></tr>'

# ─── Raccourcis sur l'écran d'accueil du téléphone ───
# page : nom court sous l'icône, dessin (icones/<dessin>-180|192|512.png, refaits par icones/icones.cjs), couleur.
# Une page absente d'ici prend l'icône du site. Ajouter un outil = une ligne.
RACCOURCIS = {
    "perfadom.html": ("Perfadom", "perfadom", "#134f91"),
    "conservation.html": ("Conservation", "conservation", "#0b5f53"),
    "benzodiazepines.html": ("Benzo", "benzodiazepines", "#8a2f1b"),
    "cytochromes.html": ("Cytochromes", "cytochromes", "#53308f"),
    "ecrasables.html": ("Écrasables", "ecrasables", "#7a1f5c"),
}
(SITE / "icones").mkdir(exist_ok=True)
VERSION_ICONES = "2"  # à augmenter si un dessin change : oblige les téléphones à relire l'image
# Secours : Safari cherche ce nom à la racine quand une page n'annonce pas d'icône
shutil.copyfile(Path(__file__).parent / "icones/memo-180.png", SITE / "apple-touch-icon.png")

def raccourci(fichier, base):
    nom, dessin, couleur = RACCOURCIS.get(fichier, ("Mémo Comptoir", "memo", "#ffffff"))
    for t in (180, 192, 512):
        shutil.copyfile(Path(__file__).parent / f"icones/{dessin}-{t}.png", SITE / f"icones/{dessin}-{t}.png")
    # Chaque outil a sa propre adresse (scope) ; le site entier reste un simple raccourci (« browser »),
    # sinon il engloberait les outils : https://web.dev/articles/building-multiple-pwas-on-the-same-domain
    adresse = fichier if fichier in RACCOURCIS else "index.html"
    (SITE / f"{dessin}.webmanifest").write_text(json.dumps({
        "name": nom if dessin == "memo" else f"{nom} | Mémo Comptoir", "short_name": nom, "lang": "fr",
        "id": f"/{adresse}", "start_url": adresse, "scope": adresse,
        "display": "browser" if dessin == "memo" else "standalone",
        "background_color": "#ffffff", "theme_color": couleur,
        "icons": [{"src": f"/icones/{dessin}-{t}.png?v={VERSION_ICONES}", "sizes": f"{t}x{t}", "type": "image/png", "purpose": u}
                  for t in (192, 512) for u in ("any", "maskable")]}, ensure_ascii=False, indent=1), encoding="utf-8")
    # L'icône est écrite dans la page : iOS 27 ne charge pas toujours celle d'une adresse et affiche une lettre
    # (constaté par le responsable du site le 30/12/2026 ; même panne décrite sur https://github.com/thats-it-dev/pi-web/pull/9)
    image = base64.b64encode((Path(__file__).parent / f"icones/{dessin}-180.png").read_bytes()).decode()
    return (f'<link rel="apple-touch-icon" sizes="180x180" href="data:image/png;base64,{image}">\n'
            f'<link rel="manifest" href="{base}{dessin}.webmanifest?v={VERSION_ICONES}">\n'
            f'<meta name="apple-mobile-web-app-title" content="{nom}">\n')

INFOS = [
    ("sources.html", "Sources et mises à jour"),
    ("avertissements.html", "Avertissements"),
    ("mentions-legales.html", "Mentions légales et confidentialité"),
    ("a-propos.html", "À propos et contact"),
]

# ─── Fenêtre d'entrée ───
# Sur l'accueil et sur chaque outil (les raccourcis du téléphone ouvrent l'outil directement).
# Les pages d'information restent libres. Code et style dans entree/.
FENETRE = """<dialog class="entree" id="entree" aria-labelledby="entree-titre">
  <h2 id="entree-titre" tabindex="-1" autofocus>Site réservé aux professionnels de santé</h2>
  <p>Ces outils sont destinés aux professionnels de santé (pharmaciens, préparateurs en officine, médecins, infirmiers) et aux étudiants. Ils ne remplacent pas un conseil médical ou pharmaceutique.</p>
  <button type="button" id="entree-oui">Je confirme être professionnel de santé ou étudiant</button>
  <a href="patient.html">Je suis un patient</a>
</dialog>
<script src="entree.js"></script>
"""
for f in ("entree.js", "entree.css"):
    shutil.copyfile(Path(__file__).parent / "entree" / f, SITE / f)
for f in ("sombre.js", "sombre.css"):  # version sombre : Auto / Jour / Nuit
    shutil.copyfile(Path(__file__).parent / "sombre" / f, SITE / f)

def page(fichier, titre, corps, description, base="", tete=""):
    garde = fichier == "index.html" or fichier in {o[0] for o in OUTILS}
    if garde:
        tete = '\n<link rel="stylesheet" href="entree.css">' + tete
    for f, _, c, p, *_ in OUTILS:  # pictogramme de l'outil devant son nom
        if f == fichier and "<h1>" in corps and f not in ATTENTE:
            corps = corps.replace("<h1>", f'<h1 class="avec-logo"><span class="logo {c}">{p}</span>', 1)
    nav = "\n    ".join(
        f'<a href="{base}{f}"{" aria-current=page" if f == fichier else ""}>{n}</a>' for f, n in INFOS)
    (SITE / fichier).write_text(f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titre}</title>
<meta name="description" content="{description}">
<link rel="icon" href="{base}icone.svg" type="image/svg+xml">
{raccourci(fichier, base)}<link rel="stylesheet" href="{base}style.css">{tete}
<link rel="stylesheet" id="sombre" href="{base}sombre.css" media="screen and (prefers-color-scheme: dark)">
<script src="{base}sombre.js"></script>
</head>
<body>
{FENETRE if garde else ""}<header><a class="marque" href="{base or ''}index.html">{LOGO}Mémo Comptoir</a></header>
<main>
{corps.strip()}
</main>
<footer>
  <nav aria-label="Informations">
    {nav}
  </nav>
</footer>
</body>
</html>
""", encoding="utf-8")

boutons = "\n".join(
    f'  <li><a class="outil {c}" href="{f}">{p}<strong>{n}</strong><span>{s}</span>{'<b class=badge>Bêta-test</b>' if f in BETA else '<b class=badge>Bientôt</b>'}</a></li>'
    for f, n, c, p, s, _ in sorted(OUTILS, key=lambda o: o[0] in ATTENTE))  # outils ouverts d'abord
page("index.html", "Mémo Comptoir : outils gratuits pour l’officine", f"""
<h1>Des outils gratuits pour l’équipe officinale</h1>
<p class="intro">Des réponses en quelques secondes, au comptoir, tirées de sources fiables mais longues à lire. Pour les professionnels de santé (pharmaciens, préparateurs en officine, médecins, infirmiers) et les étudiants.</p>
<p class="intro">Sans compte et sans publicité. Rien de ce que vous saisissez n’est enregistré ni envoyé.</p>
<ul class="outils">
{boutons}
</ul>
<p>{etat()}</p>
<p><a class="retour" href="raccourcis.html">Mettre un outil sur l’écran de mon téléphone</a></p>
""", "Outils gratuits pour les professionnels de santé (pharmaciens, préparateurs en officine, médecins, infirmiers) et les étudiants. Site en cours de construction.")

for f, n, c, p, _, but in OUTILS:
    if f in ATTENTE:
        page(f, f"{n} | Mémo Comptoir", f"""
<div class="attente {c}">
  <div class="carre">{p}</div>
  <div>
    <h1>{n}</h1>
    <p class="etat">En cours de construction</p>
    <p>{but} Il n’est pas encore disponible.</p>
    <a class="retour" href="index.html">Retour à l’accueil</a>
  </div>
</div>
""", f"{n} : en cours de construction.")

# ─── Perfadom ───
# perfadom/ contient une copie des fichiers du projet d'origine, où se modifient les règles.
# Le moteur est publié tel quel ; seuls l'habillage et l'avertissement « bêta-test » sont ajoutés ici.
def perfadom():
    src = Path(__file__).parent / "perfadom"
    html = (src / "perfadom-officine.html").read_text(encoding="utf-8")
    moteur = (src / "moteur-perfadom.js").read_text(encoding="utf-8")

    def un(texte, avant, apres):
        assert texte.count(avant) == 1, f"Perfadom : passage introuvable ou en double : {avant[:60]}"
        return texte.replace(avant, apres)

    css = re.search(r"<style>\n(.*?)</style>", html, re.S)[1]
    css = "\n".join(l for l in css.splitlines() if not l.startswith((":root", "html{", "body{", "@media (prefers-color-scheme")))
    css = re.sub(r"@media print\{:root\{[^}]*\}", "@media print{", css).replace("footer{", ".pied{")
    css = re.sub(r"(?:(?<=[{}])|^)(\s*)([^{}@]+)\{", lambda m: m[1] + ",".join(
        ".perfadom " + s.strip() for s in m[2].split(",")) + "{", css)
    # Écran seulement : titres et chiffres réduits de 20 %, petits textes de 10 %, plancher 13 px
    # (demande du responsable du site, 30/12/2026). Impression inchangée.
    taille = lambda n: n if n < 13 else n * .8 if n > 17 else max(13, n * .9)
    ecran, impr = css.split("@media print{", 1)
    ecran = re.sub(r"font-size:(\d+)px", lambda m: f"font-size:{taille(int(m[1])):g}px", ecran)
    css = ecran + "@media print{" + impr
    (SITE / "perfadom.css").write_text(css + "\n" + (src / "perfadom-site.css").read_text(encoding="utf-8"), encoding="utf-8")
    shutil.copyfile(src / "moteur-perfadom.js", SITE / "moteur-perfadom.js")

    corps = re.search(r'<div class="page">\n(.*?)</div>\n<script>', html, re.S)[1]
    corps = un(un(corps, "<main>", "<div>"), "</main>", "</div>")
    corps = un(un(corps, "<footer>", '<p class="pied">'), "</footer>", "</p>")
    # Les règles et leurs sources vont sur la page Sources ; l'outil garde un lien (demande du responsable du site, 30/12/2026)
    regles = re.search(r"<details><summary>Règles appliquées et sources</summary>\n(.*?)</details>", corps, re.S)
    corps = un(corps, regles[0], '<p class="regles"><a class="lien" href="sources.html#perfadom" target="_blank">Règles appliquées et sources</a></p>')
    corps = un(corps, 'Règles à jour au <span id="maj"></span>. ', "")
    corps = un(corps, "</h1>", """</h1>
<p class="intro">Aide à la facturation des perfusions à domicile par gravité et de l’entretien de voie centrale. Renseignez l’ordonnance, l’outil indique les forfaits.</p>
""" + dates("perfadom.html") + """
<div class="beta"><strong>Bêta-test</strong>
<p>Cet outil est à l’essai. Vérifiez chaque résultat avant de facturer.</p>
<p class="retours">Une erreur, une remarque ? Écrivez à <a href="mailto:contact@memocomptoir.fr?subject=Perfadom%20b%C3%AAta-test">contact@memocomptoir.fr</a>, sans aucune donnée de patient.</p>
<p>De 8 à 13 perfusions sur 7 jours, la combinaison Perfadom 18 + Perfadom 17 est une déduction que la CPAM n’a pas encore confirmée.</p></div>""")
    script = re.search(r"<script>\n(.*?)</script>", html, re.S)[1]
    interne, interface = script.split("// ═══ INTERFACE ═══\n")
    noyau = lambda s: s.split("const REGLES_A_JOUR_AU", 1)[1].split("\nif (typeof module")[0].strip()
    assert noyau(interne) == noyau(moteur), "Perfadom : le moteur de la page et moteur-perfadom.js diffèrent"
    interface = un(interface, '$("maj").textContent = REGLES_A_JOUR_AU;\n', "")
    page("perfadom.html", "Perfadom (bêta-test) | Mémo Comptoir",
         f'<div class="perfadom">\n{corps}</div>\n<script src="moteur-perfadom.js"></script>\n<script>\n"use strict";\n{interface}</script>',
         "Aide à la facturation des perfusions à domicile par gravité. Outil en bêta-test.",
         tete='\n<link rel="stylesheet" href="perfadom.css">\n<meta name="robots" content="noindex">')
    return regles[1].strip()

REGLES_PERFADOM = perfadom()

# ─── Conservation ───
# conservation-rcp/r/ : page, code et texte des sources. conservation-rcp/out/ : données, refaites par
# construire.py (tableaux des HUG) et extraire_rcp.py (RCP, rubriques 6.3 et 6.4).
def conservation():
    src = Path(__file__).parent / "conservation-rcp"
    def donnees(f):
        t = (src / "out" / f).read_text(encoding="utf-8")
        shutil.copyfile(src / "out" / f, SITE / f)
        return json.loads(t[t.index("{"):t.rindex("}") + 1])
    d, r = donnees("donnees-conservation.js"), donnees("donnees-rcp.js")
    assert d["controle"] == DATES["conservation.html"]["sources"], "Conservation : date de vérification différente dans DATES et dans les données"
    lire = lambda f: (src / "r" / f).read_text(encoding="utf-8")
    corps = lire("corps.html")
    assert corps.count("<!--dates-->") == 1
    corps = corps.replace("<!--dates-->", dates("conservation.html") + "\n" + lire("entete.html").strip())
    for f in ("conservation.js", "conservation.css"):
        shutil.copyfile(src / "r" / f, SITE / f)
    # donnees-rcp.js est chargé ensuite par conservation.js : la recherche s'ouvre sans l'attendre
    page("conservation.html", "Conservation (bêta-test) | Mémo Comptoir",
         corps + '<script src="donnees-conservation.js"></script>\n<script src="conservation.js"></script>',
         "Conservation d’un médicament sorti du frigo ou après ouverture, d’après les tableaux des Hôpitaux universitaires de Genève et les RCP français. Outil en bêta-test.",
         tete='\n<link rel="stylesheet" href="conservation.css">\n<meta name="robots" content="noindex">')
    hug = "https://www.hug.ch/pharmacie/recommandations/document/"
    docs = [("f", "frigo_contenu", "Que faire des médicaments en cas de rupture de la chaîne du froid ?", "révisé"),
            ("l", "conservation_liquides_oraux", "Conservation des liquides oraux après ouverture", "révisé"),
            ("t", "conservation_formes_topiques", "Conservation des formes topiques", "révisé"),
            ("p", "poudres_apres_ouverture", "Conservation des poudres après ouverture", "créé")]
    lus = [x for x in r["r"].values() if x.get("v")]
    nb = lambda n: f"{n:,}".replace(",", "\u202f")
    return lire("sources-conservation.html").format(
        hug="\n".join(f'<li><a href="{hug}{f}">{t}</a>, {e} le {d["dates"][k]}</li>' for k, f, t, e in docs),
        bdpm_n=nb(sum("u" not in x for x in lus)), ema_n=nb(sum("u" in x for x in lus)),
        lu=r["lu"], bdpm=d["bdpm"], controle=d["controle"])

SOURCES_CONSERVATION = conservation()

# ─── Benzodiazépines ───
# ../benzodiazepines/ contient la page, le code et les données (construire.py les refait).
def benzodiazepines():
    src = Path(__file__).resolve().parent.parent / "benzodiazepines"
    brut = (src / "donnees-benzodiazepines.js").read_text(encoding="utf-8")
    d = json.loads(brut[brut.index("{"):brut.rindex("}") + 1])
    assert d["maj"] == DATES["benzodiazepines.html"]["outil"], "Benzodiazépines : date différente dans DATES et dans les données"
    corps = (src / "corps.html").read_text(encoding="utf-8")
    assert corps.count("<!--dates-->") == 1
    corps = corps.replace("<!--dates-->", dates("benzodiazepines.html") + "\n" + (src / "beta.html").read_text(encoding="utf-8"))
    for f in ("benzodiazepines.js", "benzodiazepines.css", "donnees-benzodiazepines.js"):
        shutil.copyfile(src / f, SITE / f)
    page("benzodiazepines.html", "Benzodiazépines (bêta-test) | Mémo Comptoir",
         corps + '<script src="donnees-benzodiazepines.js"></script>\n<script src="benzodiazepines.js"></script>',
         "Effets des benzodiazépines en étoile et fiche patient pour un arrêt progressif. Outil en bêta-test.",
         tete='\n<link rel="stylesheet" href="benzodiazepines.css">\n<meta name="robots" content="noindex">')
    return d["bdpm"]

BDPM_BENZO = benzodiazepines()

# ─── Cytochromes ───
# ../cytochromes/ contient la page, le code et les données (construire.py les refait depuis la carte des HUG).
def cytochromes():
    src = Path(__file__).resolve().parent.parent / "cytochromes"
    brut = (src / "donnees-cytochromes.js").read_text(encoding="utf-8")
    d = json.loads(brut[brut.index("{"):brut.rindex("}") + 1])
    assert d["controle"] == DATES["cytochromes.html"]["sources"], "Cytochromes : date de vérification différente dans DATES et dans les données"
    corps = (src / "corps.html").read_text(encoding="utf-8")
    assert corps.count("<!--dates-->") == 1
    corps = corps.replace("<!--dates-->", dates("cytochromes.html") + "\n" + (src / "beta.html").read_text(encoding="utf-8"))
    for f in ("cytochromes.js", "cytochromes.css", "donnees-cytochromes.js"):
        shutil.copyfile(src / f, SITE / f)
    page("cytochromes.html", "Cytochromes (bêta-test) | Mémo Comptoir",
         corps + '<script src="donnees-cytochromes.js"></script>\n<script src="cytochromes.js"></script>',
         "Substrats, inhibiteurs et inducteurs des cytochromes et de la Pgp, d’après la carte des Hôpitaux universitaires de Genève. Outil en bêta-test.",
         tete='\n<link rel="stylesheet" href="cytochromes.css">\n<meta name="robots" content="noindex">')
    return section("cytochromes", controle=d["controle"], bdpm=d["bdpm"])

SOURCES_CYTOCHROMES = cytochromes()

# ─── Écrasables ───
# ../ecrasables/ contient la page, le code et les données (construire.py les refait depuis la liste de l'OMéDIT Normandie).
def ecrasables():
    src = Path(__file__).resolve().parent.parent / "ecrasables"
    brut = (src / "donnees-ecrasables.js").read_text(encoding="utf-8")
    v = json.loads(brut[brut.index("{"):brut.rindex("}") + 1])["v"]
    assert v["lu"] == DATES["ecrasables.html"]["sources"], "Écrasables : date de vérification différente dans DATES et dans les données"
    corps = (src / "corps.html").read_text(encoding="utf-8")
    assert corps.count("<!--dates-->") == 1
    corps = corps.replace("<!--dates-->", dates("ecrasables.html") + "\n" + (src / "beta.html").read_text(encoding="utf-8"))
    for f in ("ecrasables.js", "ecrasables.css", "donnees-ecrasables.js"):
        shutil.copyfile(src / f, SITE / f)
    page("ecrasables.html", "Écrasables (bêta-test) | Mémo Comptoir",
         corps + '<script src="donnees-ecrasables.js"></script>\n<script src="ecrasables.js"></script>',
         "Comprimés à écraser et gélules à ouvrir ou non, d’après la liste de l’OMéDIT Normandie et de la SFPC. Outil en bêta-test.",
         tete='\n<link rel="stylesheet" href="ecrasables.css">\n<meta name="robots" content="noindex">')
    return section("ecrasables", omedit=v["omedit"], bdpm=v["bdpm"])

SOURCES_ECRASABLES = ecrasables()

tableau = "\n".join(ligne_dates(f, n) for f, n, *_ in OUTILS)
page("sources.html", "Sources et mises à jour | Mémo Comptoir", f"""
<h1>Sources et mises à jour</h1>
<table class="majs">
<thead><tr><th scope="col">Outil</th><th scope="col">Dernière mise à jour</th><th scope="col">Sources vérifiées</th></tr></thead>
<tbody>
{tableau}
</tbody>
</table>
<p>{etat()} Les sources d’un outil en construction sont celles étudiées pour le préparer.</p>
<h2 id="perfadom">Perfadom</h2>
<p>Les règles ont été comparées le 31/12/2026 à la LPP telle que la HAS la reproduit en mai 2025. Le texte publié sur Légifrance n’a pas été lu.</p>
<ul>
<li>Assurance maladie, <a href="https://circulaires.ameli.fr/sites/default/files/directives/cir/2022/CIR-3-2022.pdf">circulaire CIR-3/2022</a></li>
<li>Assurance maladie, <a href="https://www.omedit-normandie.fr/media-files/23904/support_nomenclature_perfusions_a_domicile_v3.pdf">fiche « Nomenclature des perfusions à domicile »</a>, août 2019</li>
<li>LPP, perfusion à domicile, <a href="https://www.has-sante.fr/upload/docs/application/pdf/2025-06/dm-eval346_perfusion_a_domicile_rapport_2025-06-10_16-36-59_429.pdf">nomenclature reproduite par la HAS</a>, rapport de mai 2025, p. 45 à 72</li>
<li>OMéDIT Île-de-France, <a href="https://www.omedit-idf.fr/wp-content/uploads/La-perfusion-a-domicile-et-sa-facturation-Perfadom-nov-25.pdf">fiches « La perfusion à domicile et sa facturation »</a>, novembre 2025</li>
</ul>
<h3>Règles appliquées</h3>
{REGLES_PERFADOM}
<h2 id="plan-de-prise">Plan de prise</h2>
<ul>
<li><a href="https://base-donnees-publique.medicaments.gouv.fr/telechargement">Base de données publique des médicaments</a></li>
<li>OMéDIT Normandie, <a href="https://www.omedit-normandie.fr/boite-a-outils/bon-usage/liste-des-medicaments-ecrasables/liste-des-medicaments-ecrasables,3184,3511.html">liste des médicaments écrasables</a></li>
</ul>
{SOURCES_CONSERVATION}
{section("benzodiazepines", bdpm=BDPM_BENZO)}
{SOURCES_CYTOCHROMES}
{SOURCES_ECRASABLES}
<p>La version des sources d’un outil en construction sera indiquée ici à son ouverture.</p>
""", "Sources étudiées pour les outils de Mémo Comptoir.")

page("avertissements.html", "Avertissements | Mémo Comptoir", """
<h1>Avertissements</h1>
<p>Mémo Comptoir est un site d’aide gratuit, destiné aux professionnels de santé (pharmaciens, préparateurs en officine, médecins, infirmiers) et aux étudiants.</p>
<ul>
<li>Il n’est pas exhaustif et peut contenir des erreurs.</li>
<li>Il ne remplace pas le jugement du professionnel de santé.</li>
<li>Il ne calcule pas de dose et ne détecte pas les interactions médicamenteuses.</li>
<li>En cas de doute, la source d’origine fait foi.</li>
</ul>
<p>Si vous êtes un patient, demandez conseil à votre pharmacien ou à votre médecin.</p>
""", "Limites d’utilisation de Mémo Comptoir.")

page("patient.html", "Vous êtes un patient | Mémo Comptoir", """
<h1>Ce site n’est pas conçu pour vous</h1>
<p>Demandez conseil à votre pharmacien ou à votre médecin.</p>
<p><strong>Ne modifiez pas et n’arrêtez pas un traitement sans leur avis.</strong></p>
""", "Mémo Comptoir est destiné aux professionnels de santé et aux étudiants.",
     tete='\n<meta name="robots" content="noindex">')

page("mentions-legales.html", "Mentions légales et confidentialité | Mémo Comptoir", """
<h1>Mentions légales et confidentialité</h1>
<h2>Éditeur</h2>
<p>Ce site est édité à titre non professionnel. L’éditeur a choisi de rester anonyme, comme le permet l’article 1-1 de la loi n° 2004-575 du 21 juin 2004 pour la confiance dans l’économie numérique.</p>
<h2>Hébergeur</h2>
<p>GitHub, Inc. (service GitHub Pages)<br>88 Colin P. Kelly Jr. St.<br>San Francisco, CA 94107, États-Unis<br><a href="https://docs.github.com/fr/pages">docs.github.com/fr/pages</a></p>
<h2>Confidentialité</h2>
<ul>
<li>Le site ne demande aucun compte.</li>
<li>Ce que vous saisissez dans un outil reste dans votre navigateur : rien n’est enregistré ni envoyé.</li>
<li>Il ne dépose aucun cookie et n’utilise aucun outil de mesure d’audience.</li>
<li>Votre réponse à la fenêtre d’entrée (« Je confirme être professionnel de santé ou étudiant ») est gardée dans votre navigateur jusqu’à la fermeture de l’onglet, pour ne pas la redemander à chaque page. Elle n’est jamais envoyée.</li>
<li>Si vous choisissez le mode jour (soleil) ou le mode nuit (lune) en haut de page, ce choix est gardé dans votre navigateur, jusqu’à ce que vous reveniez au mode automatique (curseur au milieu) ou effaciez les données du site. Il n’est jamais envoyé.</li>
<li>Il ne charge aucun contenu depuis un autre site.</li>
<li>L’hébergeur, GitHub, enregistre et conserve l’adresse IP des visiteurs pour des raisons de sécurité (<a href="https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages">source</a>, en anglais). GitHub est une société américaine : voir sa <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">politique de confidentialité</a>.</li>
</ul>
<h2>Police de caractères</h2>
<p>Atkinson Hyperlegible, Braille Institute of America, sous <a href="polices/LICENCE-OFL.txt">licence SIL Open Font 1.1</a>.</p>
""", "Éditeur, hébergeur et confidentialité de Mémo Comptoir.")

page("a-propos.html", "À propos et contact | Mémo Comptoir", """
<h1>À propos et contact</h1>
<p>Mémo Comptoir rassemble des outils gratuits pour les équipes officinales et les étudiants. Le but : rendre utilisables en quelques secondes, au comptoir, des sources fiables mais longues à lire.</p>
<p>Le projet est créé par un docteur en pharmacie, sur son temps personnel. Le site ne contient pas de publicité.</p>
<h2>Contact</h2>
<p>Une erreur, une remarque ? Écrivez à <a href="mailto:contact@memocomptoir.fr">contact@memocomptoir.fr</a>, sans aucune donnée de patient.</p>
""", "Le projet Mémo Comptoir et son contact.")

ouverts = "\n".join(
    f'<li><a href="{f}"><img src="icones/{RACCOURCIS[f][1]}-192.png" alt="" width="56" height="56">{n}</a></li>'
    for f, n, *_ in OUTILS if f in BETA and f in RACCOURCIS)
page("raccourcis.html", "Créer un raccourci | Mémo Comptoir", f"""
<h1>Mettre un outil sur l’écran de mon téléphone</h1>
<p class="intro">Chaque outil a sa propre icône. Une fois le raccourci créé, il s’ouvre d’un seul geste.</p>
<h2>1. Ouvrez l’outil voulu</h2>
<ul class="raccourcis">
{ouverts}
<li><a href="index.html"><img class="clair" src="icones/memo-192.png" alt="" width="56" height="56">Tous les outils</a></li>
</ul>
<h2>2. Sur iPhone, avec Safari</h2>
<ol>
<li>Touchez <strong>Partager</strong> (un carré avec une flèche vers le haut). S’il n’est pas visible, touchez d’abord les trois points, à côté de l’adresse.</li>
<li>Faites défiler, puis touchez <strong>Sur l’écran d’accueil</strong>.</li>
<li>Touchez <strong>Ajouter</strong>.</li>
</ol>
<h2>2. Sur Android, avec Chrome</h2>
<ol>
<li>Touchez les <strong>trois points</strong>, à droite de l’adresse.</li>
<li>Touchez <strong>Ajouter à l’écran d’accueil</strong>, <strong>Installer</strong> ou <strong>Créer un raccourci</strong>, selon votre téléphone.</li>
<li>Confirmez.</li>
</ol>
<p>Recommencez pour chaque outil. Pour enlever une icône, supprimez-la comme une autre : rien n’est perdu, le site n’enregistre rien de ce que vous saisissez.</p>
<p class="maj">Les noms des menus peuvent changer avec la version du téléphone. Aide officielle : <a href="https://support.apple.com/fr-fr/guide/iphone/iphea86e5236/ios">Apple</a>, <a href="https://support.google.com/chrome/answer/15085120?hl=fr&amp;co=GENIE.Platform%3DAndroid">Google Chrome</a>.</p>
""", "Créer une icône pour chaque outil de Mémo Comptoir sur l’écran d’accueil d’un iPhone ou d’un téléphone Android.")

page("404.html", "Page introuvable | Mémo Comptoir", """
<h1>Page introuvable</h1>
<p>Cette adresse ne correspond à aucune page du site.</p>
<a class="retour" href="/index.html">Retour à l’accueil</a>
""", "Page introuvable.", base="/")
