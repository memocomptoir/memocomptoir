"use strict";
(() => {
const D = BENZO, $ = id => document.getElementById(id), NR = "non renseigné";
const AXES = [["Anxiété somatique (angoisse)", ["Anxiété", "somatique"]], ["Anxiété psychique", ["Anxiété", "psychique"]], ["Effet antiépileptique", ["Anti-", "épileptique"]], ["Effet myorelaxant", ["Myo-", "relaxant"]], ["Effet hypno-sédatif", ["Hypno-", "sédatif"]]];
const MOTS = ["nul", "très faible", "faible", "moyen", "puissant", "très puissant"];
const AFFICHE = "https://www.respadd.org/publications/les-benzodiazepines-et-leurs-etoiles/", ARTICLE = "https://orbi.uliege.be/handle/2268/257616";
const HAS = "https://www.has-sante.fr/upload/docs/application/pdf/2015-06/";
const lien = c => `https://base-donnees-publique.medicaments.gouv.fr/medicament/${c}/extrait`;
const norm = s => s.toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9]+/g, " ").trim();
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const joli = s => s.toLowerCase().replace(/(^|[\s-])\p{L}/gu, x => x.toUpperCase());

// Marques propres (sans le nom de la molécule), affichées sur les boutons
D.mol.forEach(m => {
  m.N = norm(m.n);
  const court = m.N.split(" ")[0];
  m.b = [...new Set(m.p.map(p => p[1].split(/\s\d|,/)[0].replace(/ (1 POUR CENT)$/, "").trim()))].filter(b => !norm(b).startsWith(court)).map(joli);
});
// ─── Étoile : cinq pointes indépendantes sur une grille en pentagone ───
const pt = (i, r) => { const a = (-90 + 72 * i) * Math.PI / 180; return [Math.cos(a) * r, Math.sin(a) * r]; };
const f1 = n => n.toFixed(1);
function dessin(m) {
  const U = 26, poly = r => [0, 1, 2, 3, 4].map(i => pt(i, r).map(f1).join(",")).join(" ");
  const grille = [5, 4, 3, 2, 1].map(n => `<polygon points="${poly(n * U)}" fill="${n % 2 ? "#fff" : "#f3f3f3"}" stroke="#8a8a8a" stroke-width="${n === 5 ? 2 : 1}"/>`).join("");
  const pointes = m.v.map((v, i) => {
    if (!v) return "";
    const [x, y] = pt(i, v * U), [g, h] = pt(i - .5, 11), [k, l] = pt(i + .5, 11);
    return `<path class="encre" d="M0 0L${f1(g)} ${f1(h)}L${f1(x)} ${f1(y)}L${f1(k)} ${f1(l)}Z" fill="#8a2f1b" stroke="#8a2f1b" stroke-width="2" stroke-linejoin="round"/>`;
  }).join("");
  const textes = AXES.map(([, t], i) => {
    const [x, y] = pt(i, 5 * U + 14), an = i === 0 ? "middle" : i < 3 ? "start" : "end", v = m.v[i];
    const dx = i === 2 ? -14 : i === 3 ? 14 : 0, y0 = i === 0 ? y - 34 : i === 2 || i === 3 ? y + 8 : y - 16;
    return `<text text-anchor="${an}" font-size="16"><tspan x="${f1(x + dx)}" y="${f1(y0)}">${t[0]}</tspan><tspan x="${f1(x + dx)}" dy="17">${t[1]}</tspan><tspan x="${f1(x + dx)}" dy="${v === null ? 17 : 24}" font-size="${v === null ? 14 : 24}" font-weight="700">${v === null ? NR : v}</tspan></text>`;
  }).join("");
  const dit = m.v[0] === null ? "effets non renseignés" : m.v.map((v, i) => `${AXES[i][0]} ${v} sur 5`).join(", ");
  return `<svg viewBox="-232 -196 464 372" role="img" aria-label="Étoile de ${esc(m.n)} : ${dit}">${grille}${pointes}${textes}</svg>`;
}
const vide = m => m.v[0] === null;
function carte(m) {
  const dose = m.d ? `Profil à la dose de ${m.d}` : m.d2 ? `Profil à la dose de ${m.d2} <small>(d’après l’article de 2004, l’affiche n’indique pas la dose)</small>` : `Dose : ${NR}e`;
  return `<section class="carte"><h3>${esc(m.n)}</h3><p class="dose">${dose}</p>
<div class="duo">${dessin(m)}<table class="notes"><tbody>${AXES.map(([n], i) => `<tr><th scope="row">${n}</th><td>${m.v[i] === null ? NR : `<b>${m.v[i]}</b>/5 ${MOTS[m.v[i]]}`}</td></tr>`).join("")}</tbody></table></div>
${vide(m) ? `<p class="avis">Cette molécule ne figure pas sur l’affiche. Ses effets ne sont donc pas cotés ici, ce qui ne veut pas dire qu’ils sont nuls.</p>` : ""}${m.r ? `<p class="avis">${m.r}</p>` : ""}</section>`;
}

let choisi = null, autre = null;
$("liste").innerHTML = `<ul class="puces">${D.mol.map(m => `<li><button type="button" data-k="${m.k}" aria-pressed="false">${esc(m.n.split(" ")[0])}<small>${esc(m.b.join(", ") || "génériques")}</small></button></li>`).join("")}</ul>`;
function montrer(m) {
  if (m !== choisi) { autre = null; $("patient").innerHTML = ""; }
  choisi = m;
  let ind = "", ul = false;
  m.ind.forEach(([p, t]) => { if (p && !ul) ind += "<ul>"; if (!p && ul) ind += "</ul>"; ul = !!p; ind += p ? `<li>${esc(t)}</li>` : `<p>${esc(t)}</p>`; });
  if (ul) ind += "</ul>";
  $("etoile").innerHTML = `<h2 class="titre" tabindex="-1">${esc(m.n)}</h2>
<p class="sous">${m.b.length ? esc(m.b.join(", ")) + (m.p.some(p => norm(p[1]).startsWith(m.N.split(" ")[0])) ? " et génériques" : "") : "Génériques uniquement"}${m.a ? " · apparenté aux benzodiazépines" : ""}</p>
<div class="cartes${autre ? " deux" : ""}">${carte(m)}${autre ? carte(autre) : ""}</div>
<p class="avis"><b>Une étoile vaut pour la dose indiquée.</b> ${autre ? "Rien n’indique que ces deux doses soient équivalentes. " : ""}Elle ne permet pas de comparer les doses ni de remplacer une molécule par une autre. Une note décrit un effet, pas une indication.</p>
<div class="non-imp"><h3><label for="autre">Afficher une autre étoile à côté</label></h3>
<select id="autre"><option value="">Aucune</option>${D.mol.filter(x => x !== m).map(x => `<option value="${x.k}"${x === autre ? " selected" : ""}>${esc(x.n)}${x.b.length ? " (" + esc(x.b.join(", ")) + ")" : ""}</option>`).join("")}</select>
<div class="actions"><button type="button" class="noir" id="impEtoile">Imprimer l’étoile</button><button type="button" class="noir" id="ouvrir">Préparer la fiche patient</button><button type="button" id="retour">Choisir un autre médicament</button></div></div>
<h3>Indications officielles</h3>${ind}
<p class="rcp">Source : RCP de <a href="${lien(m.ref)}">${esc(m.refn)}</a>, mis à jour le ${m.rcp}. Elles peuvent différer selon la présentation.</p>
<details class="non-imp"><summary>${m.p.length === 1 ? "La présentation orale commercialisée et son RCP" : `Les ${m.p.length} présentations orales commercialisées et leur RCP`}</summary><ul>${m.p.map(p => `<li><a href="${lien(p[0])}">${esc(p[1])}</a></li>`).join("")}</ul></details>`;
  $("autre").onchange = e => { autre = D.mol.find(x => x.k === e.target.value) || null; montrer(m); $("autre").focus(); };
  $("retour").onclick = () => { $("choisir").focus({ preventScroll: true }); $("choisir").scrollIntoView(); };
  $("impEtoile").onclick = () => imprimer(false);
  $("ouvrir").onclick = () => { fiche(m); $("patient").querySelector("h2").focus(); $("patient").scrollIntoView(); };
}

// ─── Fiche patient : les paliers sont écrits par le professionnel, l'outil ne calcule rien ───
function fiche(m) {
  const nom = m => m.b.length === 1 ? `${m.b[0]} (${m.n.toLowerCase()})` : m.n;
  const ligne = i => `<tr>${[["Du", "c1"], ["Au", "c1"], ["Dose à prendre", "c3"], ["Mon ressenti", ""]].map(([t]) => `<td data-t="${t === "Dose à prendre" ? "Dose" : t === "Mon ressenti" ? "Ressenti" : t}"><input data-c="${t}" aria-label="${t}, palier ${i + 1}" autocomplete="off"></td>`).join("")}</tr>`;
  $("patient").innerHTML = `<div class="ecran"><h2 class="titre" tabindex="-1">Fiche patient</h2>
<p>Remplissez les champs utiles, ou imprimez la fiche vide pour l’écrire à la main. Rien n’est enregistré ni envoyé.</p>
<div class="champs">
<p class="large"><label for="fMed">Médicament</label><select id="fMed">${D.mol.map(x => `<optgroup label="${esc(x.n)}"><option value="${x.k}"${x === m ? " selected" : ""}>${esc(nom(x))}, dosage non précisé</option>${x.p.map(p => `<option value="${x.k}|${p[0]}">${esc(p[1])}</option>`).join("")}</optgroup>`).join("")}</select></p>
<p class="large"><label for="fPoso">Posologie actuelle</label><input id="fPoso" autocomplete="off" placeholder="telle qu’écrite sur l’ordonnance"></p>
<p><label for="fDebut">Début de la première étape</label><input id="fDebut" type="date"></p>
<p><label for="fDuree">Durée de chaque étape</label><select id="fDuree"><option value="">À écrire à la main</option>${[1, 2, 3, 4].map(n => `<option value="${n}">${n} semaine${n > 1 ? "s" : ""}</option>`).join("")}</select></p>
</div>
<p class="aide">Les dates se remplissent seules. Les doses s’écrivent dans le tableau, selon la décision du prescripteur : l’outil ne les calcule pas.</p>
<p id="fEfface" role="status"></p><div id="fAvis"></div>
<details><summary>Repères de réduction publiés</summary><ul>
<li><a href="https://www.omedit-grand-est.ars.sante.fr/media/128881/download">OMéDIT Grand Est, septembre 2024</a> : un quart de la posologie toutes les 2 à 4 semaines, avec des étapes d’au moins 2 semaines.</li>
<li><a href="${HAS}fiche_memo_rapport_elaboration_arret_benzodiazepines__2015_06_17.pdf">HAS, rapport de juin 2015</a> : arrêt sur 4 à 10 semaines le plus souvent. Il cite aussi une recommandation britannique : 5 à 10 % toutes les 1 à 2 semaines, ou un huitième toutes les 2 semaines.</li></ul>
<p>Ces repères diffèrent : le prescripteur choisit.</p></details>
<p>Deux documents plus complets existent : le <a href="${HAS}fm_has_-_calendrier_de_suivi.pdf">calendrier de suivi de la HAS</a> (juin 2015) et l’<a href="https://www.omedit-grand-est.ars.sante.fr/media/136531/download">ordonnance de déprescription de l’OMéDIT Grand Est</a> (septembre 2024).</p>
<div class="actions"><button type="button" class="noir" id="impFiche">Imprimer la fiche</button><button type="button" id="fermer">Fermer la fiche</button></div></div>
<section class="feuille"><h2>J’arrête progressivement mon médicament</h2>
<p><b>Médicament : <span id="oMed"></span></b></p><p id="oPoso" hidden></p>
<p class="regle">N’arrêtez pas d’un coup. Ne changez pas la dose sans en parler à votre médecin ou à votre pharmacien.</p>
<h3>Mes étapes, décidées avec mon médecin</h3>
<table><colgroup><col class="c1"><col class="c1"><col class="c3"><col></colgroup><thead><tr><th scope="col">Du</th><th scope="col">Au</th><th scope="col">Dose à prendre</th><th scope="col">Mon ressenti</th></tr></thead><tbody>${[...Array(7).keys()].map(ligne).join("")}</tbody></table>
<h3>Ce que je peux ressentir</h3>
<p>Des signes peuvent apparaître pendant la diminution. Notez-les et parlez-en à votre médecin ou à votre pharmacien.</p>
<div class="signes"><ul><li>anxiété, nervosité, irritabilité</li><li>insomnie, cauchemars</li><li>maux de tête, fatigue</li></ul><ul><li>raideurs ou faiblesse musculaires</li><li>tremblements, palpitations, vertiges</li><li>nausées, perte d’appétit</li></ul></div>
<p><b>En cas de convulsions ou de confusion, appelez le 15 ou le 112.</b></p>
<div class="contacts"><span>Médecin :</span><span>Tél. :</span><span>Pharmacie :</span><span>Tél. :</span><span>Prochain rendez-vous :</span></div>
<p class="bas">Sources : HAS, signes rapportés lors de l’arrêt des benzodiazépines, juin 2015 ; ANSM, brochure « Anxiété et médicaments », avril 2025 ; RCP de <span id="oRcp"></span>. Fiche Mémo Comptoir mise à jour le ${D.maj}. Elle ne remplace pas l’avis de votre médecin.</p></section>`;
  const maj = () => {
    const [k, c] = $("fMed").value.split("|"), x = D.mol.find(y => y.k === k), p = c && x.p.find(y => y[0] === c);
    $("oMed").textContent = p ? (norm(p[1]).startsWith(x.N.split(" ")[0]) ? p[1] : `${p[1]} (${x.n.toLowerCase()})`) : nom(x);
    $("oRcp").textContent = `${x.refn}, ${x.rcp}`;
    $("oPoso").hidden = !$("fPoso").value.trim(); $("oPoso").textContent = `Posologie actuelle : ${$("fPoso").value.trim()}`;
    $("fAvis").innerHTML = x.e ? `<p class="avis"><b>${esc(x.n)} : traitement possible d’une épilepsie.</b> Vérifiez l’indication. Cette fiche ne convient pas à un traitement antiépileptique.</p>` : "";
  };
  const dates = () => {                       // dates seulement : aucune dose n'est calculée
    const d = $("fDebut").value, n = +$("fDuree").value; if (!d || !n) return;
    const [a, mo, j] = d.split("-").map(Number), jour = i => new Date(a, mo - 1, j + i).toLocaleDateString("fr-FR", { day: "2-digit", month: "2-digit", year: "2-digit" });
    $("patient").querySelectorAll(".feuille tbody tr").forEach((tr, i) => {
      tr.querySelector('[data-c="Du"]').value = jour(i * n * 7); tr.querySelector('[data-c="Au"]').value = jour((i + 1) * n * 7 - 1);
    });
  };
  $("fPoso").oninput = () => { $("fEfface").textContent = ""; maj(); };
  $("fMed").onchange = () => {                // une posologie ou une dose ne doit jamais passer d'un médicament (ou dosage) à l'autre
    const L = [$("fPoso"), ...$("patient").querySelectorAll('[data-c="Dose à prendre"], [data-c="Mon ressenti"]')], plein = L.some(i => i.value);
    L.forEach(i => { i.value = ""; });
    $("fEfface").textContent = plein ? "Médicament changé : la posologie, les doses et le ressenti ont été effacés." : ""; maj();
  }; $("fDebut").onchange = $("fDuree").onchange = dates; maj();
  $("impFiche").onclick = () => imprimer(true);
  $("fermer").onclick = () => { $("patient").innerHTML = ""; ($("ouvrir") || $("choisir")).focus(); };
}
function imprimer(f) { document.body.classList.toggle("fiche", f); window.print(); }
window.addEventListener("afterprint", () => document.body.classList.remove("fiche"));

$("liste").addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b) return;
  montrer(D.mol.find(m => m.k === b.dataset.k));
  $("liste").querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b));
  const t = $("etoile").querySelector("h2"); t.focus({ preventScroll: true }); t.scrollIntoView();
});
$("sources").innerHTML = `<p><b>Sources</b></p><ul>
<li>Étoiles : <a href="${AFFICHE}">« Les benzodiazépines et leurs étoiles »</a>, RESPADD, © Pr Marc Ansseau (Université de Liège), juin 2025, avec l’accord du RESPADD. Notes relevées sur l’affiche, dessin refait.</li>
<li>Méthode : <a href="${ARTICLE}">M. Ansseau, Journal de Pharmacie de Belgique</a>, 2004. Chaque étoile montre la plus forte dose orale vendue en Belgique. La note antiépileptique vient de la littérature.</li>
<li>Noms et indications : <a href="https://base-donnees-publique.medicaments.gouv.fr/">Base de données publique des médicaments</a>, mise à jour du ${D.bdpm}.</li>
<li>Fiche patient : HAS, <a href="${HAS}fm_-_signes_a_larret_des_benzodiazepines.pdf">signes rapportés lors de l’arrêt</a>, juin 2015 ; ANSM, <a href="https://ansm.sante.fr/uploads/2025/04/04/ansm-bum-brochure-anxiete-gp.pdf">« Anxiété et médicaments »</a>, avril 2025.</li></ul>
<p>Outil d’aide, non exhaustif. Il ne remplace pas le jugement du professionnel.</p>`;
})();
