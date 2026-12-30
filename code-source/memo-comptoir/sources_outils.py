"""Détail des sources, une section par outil, à un seul endroit (demande du responsable du site, 30/12/2026).
Dans l'outil : une ligne courte « Source : … » qui mène à sources.html#<outil>. Ici : tout le détail.
section(outil, **dates) : le texte. panneau(html, texte, outil) : pour les pages de test en un seul fichier,
range la section en bas de page, visible seulement quand on touche le lien."""

CARTE = "https://www.hug.ch/sites/interhug/files/structures/pharmacologie_et_toxicologie_cliniques/images/carte_des_cytochromes_2020.pdf"
BASE = "https://base-donnees-publique.medicaments.gouv.fr/"
OMEDIT = "https://www.omedit-normandie.fr/boite-a-outils/bon-usage/liste-des-medicaments-ecrasables/liste-des-medicaments-ecrasables,3184,3511.html"
HAS = "https://www.has-sante.fr/upload/docs/application/pdf/2015-06/"

SECTIONS = {
"benzodiazepines": f"""<h2 id="benzodiazepines">Benzodiazépines</h2>
<ul>
<li>Étoiles : <a href="https://www.respadd.org/publications/les-benzodiazepines-et-leurs-etoiles/">« Les benzodiazépines et leurs étoiles »</a>, RESPADD, © Pr Marc Ansseau (Université de Liège), juin 2025. Notes relevées sur l’affiche, dessin refait.</li>
<li>Méthode : <a href="https://orbi.uliege.be/handle/2268/257616">M. Ansseau, Journal de Pharmacie de Belgique</a>, 2004. Chaque étoile montre la plus forte dose orale vendue en Belgique. La note antiépileptique vient de la littérature.</li>
<li>Noms et indications : <a href="{BASE}">Base de données publique des médicaments</a>, mise à jour du {{bdpm}}. Le RCP utilisé est indiqué sous les indications.</li>
<li>Fiche patient : HAS, <a href="{HAS}fm_-_signes_a_larret_des_benzodiazepines.pdf">signes rapportés lors de l’arrêt</a>, juin 2015 ; ANSM, <a href="https://ansm.sante.fr/uploads/2025/04/04/ansm-bum-brochure-anxiete-gp.pdf">« Anxiété et médicaments »</a>, avril 2025.</li>
<li>Repère de réduction, notre choix : <a href="https://www.omedit-grand-est.ars.sante.fr/media/128881/download">OMéDIT Grand Est</a>, septembre 2024, un quart de la posologie toutes les 2 à 4 semaines, avec un arrêt sur 8 à 12 semaines, parfois plus.</li>
<li>Calcul des doses : l’outil propose aussi des baisses égales toutes les 2 semaines, plus petites. Cette répartition, le calcul sur la dose de départ et le partage entre les prises sont des choix de l’outil, sans source publiée. Les fractions de comprimé viennent du nom officiel (sécable, quadrisécable).</li>
<li>Repère non retenu : le NICE britannique. Son <a href="https://www.nice.org.uk/guidance/ng215">guide NG215</a> demande une réduction lente, proportionnée à la dose et plus faible quand la dose baisse. La HAS, dans son <a href="{HAS}fiche_memo_rapport_elaboration_arret_benzodiazepines__2015_06_17.pdf">rapport de juin 2015</a> (page 11), cite un texte plus ancien du NICE : 5 à 10 % toutes les 1 à 2 semaines, ou un huitième toutes les 2 semaines.</li>
</ul>""",
"cytochromes": f"""<h2 id="cytochromes">Cytochromes</h2>
<ul>
<li>Hôpitaux universitaires de Genève, <a href="{CARTE}">carte des cytochromes</a>, mars 2020. Contrôlée le {{controle}}.</li>
<li>Noms français : <a href="{BASE}">base de données publique des médicaments</a>, mise à jour du {{bdpm}}.</li>
</ul>
<p>L’outil recopie la carte. Une donnée plus récente peut la contredire : le RCP prime.</p>""",
"ecrasables": f"""<h2 id="ecrasables">Écrasables</h2>
<ul>
<li><a href="{OMEDIT}">OMéDIT Normandie et Société française de pharmacie clinique, liste nationale</a>, ligne la plus récente du {{omedit}}. Usage non commercial.</li>
<li>Noms des produits : <a href="{BASE}">Base de données publique des médicaments</a>, mise à jour du {{bdpm}}.</li>
</ul>
<p>La liste ne contient pas de code produit : le lien avec les produits du commerce se fait par molécule, dosage et forme.</p>""",
}

def section(outil, /, **dates):
    return SECTIONS[outil].format(**dates)

STYLE = ("<style>#detail-sources{display:none}#detail-sources:target{display:block;margin-top:40px;padding-top:16px;border-top:4px solid #111}"
         "#detail-sources h3{margin:20px 0 6px;font-size:1rem}@media print{#detail-sources{display:none!important}}</style>")

def panneau(html, texte, outil):
    lien = f'href="sources.html#{outil}" target="_blank"'
    assert lien in html, f"{outil} : aucun lien vers le détail des sources"
    html = html.replace(lien, 'href="#detail-sources"')
    assert "sources.html" not in html and html.count("</main>") == 1
    return html.replace("</main>", f'<section id="detail-sources">{texte}\n<p><a class="retour" href="#" onclick="history.back();return false">Revenir à l’outil</a></p>\n'
                        f'<p class="maj">Aperçu : en ligne, ce texte sera sur la page « Sources et mises à jour ».</p></section>{STYLE}</main>')
