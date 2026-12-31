"use strict";
(() => {
const D = CONSERVATION, $ = id => document.getElementById(id);
const URL_HUG = "https://www.hug.ch/pharmacie/recommandations/document/";
const DOC = {
  f: ["Que faire des médicaments en cas de rupture de la chaîne du froid ?", "frigo_contenu", "dernière révision"],
  l: ["Conservation des liquides oraux après ouverture", "conservation_liquides_oraux", "dernière révision"],
  t: ["Conservation des formes topiques", "conservation_formes_topiques", "dernière révision"],
  p: ["Conservation des poudres après ouverture", "poudres_apres_ouverture", "créé"]
};
const MOTIF = {
  nom: "nom différent en France", pre: "présentation différente", fnp: "forme non précisée par les HUG", voi: "voie d’administration différente",
  var: "variante du vaccin différente", dnp: "dosage non précisé par les HUG", dni: "dosage non comparable d’après les noms",
  dif: "dosage différent", for: "forme différente"
};
const ABR = { fiol: "flacon", ser: "seringue", amp: "ampoule", cpr: "comprimé", caps: "capsule", ov: "ovule", pdre: "poudre", pom: "pommade", susp: "suspension",
  sol: "solution", lot: "lotion", gttes: "gouttes", gtt: "gouttes", gtte: "gouttes", inj: "injectable", opht: "ophtalmique", sec: "poudre sèche",
  buv: "buvable", conc: "concentré", perf: "perfusion", shamp: "shampooing", inhal: "à inhaler", pce: "pièce" };
const norm = s => s.toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g, "").replace(/œ/g, "oe").replace(/[^a-z0-9]+/g, " ").trim();
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const marque = s => s.split(/\s\(?\d|,/)[0].trim();
const lienFiche = cis => `https://base-donnees-publique.medicaments.gouv.fr/medicament/${cis}/extrait`;
const NR = "non renseigné";
// RCP français, chargés après les tableaux des HUG (fichier unique, le même pour toutes les recherches).
// v = [6.3, 6.4, phrases « après ouverture », phrases « hors du frigo » (position, longueur…), frigo, [doute ouvert, doute frigo, phrases écartées ouvert, frigo]], u = PDF européen, j = date, n = présentations si doute
let B = typeof RCP === "undefined" ? null : RCP, echec = false;
const rcp = f => B && B.r[f[0]];
const phrases = (v, m) => { const t = B.t[v[0]] + "\n" + B.t[v[1]], L = v[m === "o" ? 2 : 3], R = []; for (let i = 0; i < L.length; i += 2) R.push(t.slice(L[i], L[i] + L[i + 1])); return R; };
const repere = (f, m) => ((rcp(f) || {}).v || []).flatMap(v => phrases(v, m).slice(0, 1));
const pdf = u => u.startsWith("http") ? u : `https://www.ema.europa.eu/fr/documents/product-information/${u}-epar-product-information_fr.pdf`;
const ATTENTE = () => echec ? "RCP non chargés : vérifiez la connexion, puis rechargez la page" : "RCP en cours de chargement…";
// La même rubrique couvre plusieurs présentations : délai « à vérifier », ou phrases d’une autre présentation écartées
const signe = (v, m, k) => !!(v[5] && v[5][k + (m === "o" ? 0 : 1)]);
const douteux = (f, m) => { const x = rcp(f) || {}; return !!x.v && (!!x.n && new Set(repere(f, m)).size > 0 || x.v.some(v => signe(v, m, 0))); };
let filtre = "tous", mode = "", dernier = [], choisi = null;

// ─── Index ───
// Lignes des HUG, avec les noms français rapprochés et leurs molécules
D.lignes.forEach((r, i) => {
  r.i = i; r.mode = r.s === "f" ? "f" : "o";
  const fr = (r.m || []).map(m => D.fr[m[0]]);
  r.nomN = norm(r.n);
  r.frN = [...new Set(fr.map(f => norm(marque(f[1]))))];
  r.net = (r.m || []).some(m => !m[2].includes("pre")) ? 1 : 0;   // au moins une présentation sans écart
  r.molN = norm([r.d || "", r.k !== undefined ? D.mol[r.k] : "", ...fr.map(f => D.mol[f[2]])].join(" "));
});
// Marques françaises : un résultat par marque et molécule
const marques = new Map();
D.fr.forEach(f => {
  const nom = marque(f[1]), cle = norm(nom) + "|" + f[2];
  if (!marques.has(cle)) marques.set(cle, { nom, nomN: norm(nom), molN: norm(D.mol[f[2]]), k: f[2], p: [] });
  marques.get(cle).p.push(f);
});
const lies = { f: new Set(), o: new Set() };   // produits français déjà rattachés à une ligne
D.lignes.forEach(r => (r.m || []).forEach(m => lies[r.mode].add(D.fr[m[0]][0])));

// ─── Recherche ───
function distance(a, b, max) {                  // distance d'édition, arrêtée au-delà de max
  if (Math.abs(a.length - b.length) > max) return max + 1;
  let p = Array.from({ length: b.length + 1 }, (_, j) => j), pp;
  for (let i = 1; i <= a.length; i++) {
    const c = [i];
    for (let j = 1; j <= b.length; j++) {
      c[j] = Math.min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) c[j] = Math.min(c[j], pp[j - 2] + 1);
    }
    pp = p; p = c;
  }
  return p[b.length];
}
function note(q, texte, flou) {                 // 0 = rien ; plus c'est haut, plus c'est proche
  if (!texte) return 0;
  if (texte === q) return 100;
  if (texte.startsWith(q)) return 90;
  const mots = texte.split(" "), t = q.split(" ");
  if (t.every(x => mots.some(m => m.startsWith(x)))) return 70;
  if (!flou || q.length < 5) return 0;
  const max = q.length < 8 ? 1 : 2;
  if (t.every(x => mots.some(m => m.startsWith(x) || x.length > 4 && distance(x, m.slice(0, Math.max(x.length, Math.min(m.length, x.length + 1))), max) <= max))) return 30;
  return 0;
}
function chercher(q) {
  q = norm(q);
  const passe = flou => {
    const R = [];
    for (const r of D.lignes) if (r.mode === mode) {
      const v = Math.max(note(q, r.nomN, flou) + 5, ...r.frN.map(x => note(q, x, flou) + 5), note(q, r.molN, flou) * .6 + 5);
      if (v > 5) R.push([v, r.nomN, r]);
    }
    for (const m of marques.values()) {
      if (m.p.every(f => lies[mode].has(f[0]))) continue;
      const v = Math.max(note(q, m.nomN, flou), note(q, m.molN, flou) * .6);   // par nom, puis par molécule
      if (v) R.push([v, m.nomN, m]);
    }
    // les lignes des HUG d’abord, puis les marques « non renseignées »
    return R.sort((a, b) => (a[2].nom !== undefined) - (b[2].nom !== undefined) || b[0] - a[0] || (b[2].net || 0) - (a[2].net || 0) || a[1].localeCompare(b[1])).map(x => x[2]);
  };
  const exact = passe(false);
  return exact.length ? [exact, false] : [passe(true), true];
}

// ─── Affichage ───
const molecule = r => r.d || (r.k !== undefined ? D.mol[r.k] : "");
function resume(r) {
  if (r.mode === "f") return `Retour au frigo : ${r.a ? r.a.replace(/\s*\n\s*/g, " ; ") : NR}. Ambiante : ${r.b ? r.b.replace(/\s*\n\s*/g, " ; ") : NR}.`;
  return r.a + (r.t ? ", " + temperature(r) : "") + ".";
}
const temperature = r => r.t === "Frigo" ? "au frigo (2 à 8 °C)" : r.t ? "à température ambiante (15 à 25 °C)" : "";
const absent = r => r.nom !== undefined;
const produits = r => absent(r) ? r.p.filter(f => !lies[mode].has(f[0])) : (r.m || []).map(m => D.fr[m[0]]);
const dansRcp = r => produits(r).some(f => repere(f, mode).length);
const court = t => t.length > 150 ? t.slice(0, 150).replace(/\s\S*$/, "") + " […]" : t;
function resumeRcp(r) {
  if (!B) return ATTENTE();
  const P = produits(r), t = [...new Set(P.flatMap(f => repere(f, mode)))];
  if (t.length && P.some(f => douteux(f, mode))) return "RCP : à vérifier, délais selon la présentation, à ouvrir";
  if (t.length === 1) return `RCP : « ${court(t[0])} »`;
  if (t.length) return `RCP : ${t.length} formulations selon la présentation, à ouvrir`;
  if (P.some(f => rcp(f) && !rcp(f).v)) return "Non renseigné par les HUG. RCP européen à consulter";
  if (mode === "f" && P.some(f => (rcp(f) || {}).v && rcp(f).v.some(v => v[4]))) return "Non renseigné : le RCP demande le frigo, aucune tolérance hors du frigo repérée";
  return "Non renseigné";
}
function lister() {
  const q = $("q").value, z = $("resultats");
  choisi = null; $("fiche").innerHTML = "";
  if (!mode || norm(q).length < 2) { z.innerHTML = ""; dernier = []; return; }
  const [T, flou] = chercher(q);
  const VUE = { tous: () => true, hug: r => !absent(r), rcp: dansRcp, non: r => absent(r) && !dansRcp(r) }, nb = {};
  for (const k in VUE) nb[k] = T.filter(VUE[k]).length;
  const R = T.filter(VUE[filtre]); dernier = R.slice(0, 25);
  if (!T.length) {
    z.innerHTML = `<p class="compte">Aucun résultat</p><p>Rien dans les HUG ni dans les RCP lus pour cette recherche. Vérifiez l’orthographe ou essayez la molécule. Sinon, consultez le RCP sur la <a href="https://base-donnees-publique.medicaments.gouv.fr">base publique des médicaments</a>.</p>`;
    return;
  }
  z.innerHTML = `<div class="filtre" role="group" aria-label="Filtrer selon la source">${[["tous", "Tous"], ["hug", "HUG"], ["rcp", "RCP français"], ["non", "Non renseignés"]].map(([v, t]) =>
    `<button type="button" data-filtre="${v}" aria-pressed="${v === filtre}">${t} (${B || v === "tous" || v === "hug" ? nb[v] : "…"})</button>`).join("")}</div>
<p class="compte">${flou ? "Aucun nom exact. Noms proches : " : ""}${R.length || "Aucun"} résultat${R.length > 1 ? "s" : ""}${R.length || filtre === "tous" ? "" : " avec ce filtre"}${R.length > 25 ? ", les 25 premiers sont affichés : précisez le nom" : ""}</p>
<ul class="liste">${dernier.map((r, i) => r.p && r.nom !== undefined
    ? `<li><button type="button" class="vide" data-i="${i}"><strong>${esc(r.nom)}${r.p.some(f => lies[mode].has(f[0])) ? " (autres présentations)" : ""}</strong>${esc(D.mol[r.k])}<br>${esc(resumeRcp(r))}</button></li>`
    : `<li><button type="button" data-i="${i}"><strong>${esc(r.n)}</strong>${esc(molecule(r) || "Molécule : " + NR)}<br>${esc(resume(r))}${!(r.m || []).length ? "<br>Produit suisse, non rapproché d’un produit français" : ""}</button></li>`).join("")}</ul>`;
}
const caseH = (titre, val, dessous) => `<div class="case${val ? "" : " nr"}"><p><b>${titre}</b></p><p class="val">${esc(val || "Non renseigné")}</p><p>${dessous}</p></div>`;
function abreviations(r) {
  const v = [...new Set(r.n.split(/[^A-Za-zÀ-ÿ]+/))].filter(w => ABR[w]);
  return v.length ? `<p class="aide">Abréviations : ${v.map(w => `${w} = ${ABR[w]}`).join(", ")}.</p>` : "";
}
const source = r => `<p class="src"><a href="${URL_HUG}${DOC[r.s][1]}">Source : HUG, ${D.dates[r.s]}, p. ${r.p}</a></p>`;
const COMMENT = `<p class="src"><a href="sources.html#conservation" target="_blank">Comment on source</a></p>`;
function autres(k, sauf) {
  if (k === undefined) return "";
  const l = D.lignes.filter(r => r.mode === mode && r.k === k && r !== sauf);
  if (!l.length) return "";
  return `<details class="plus"><summary>Même molécule dans les HUG, autres produits (${l.length})</summary><p>Ces délais ne s’appliquent pas ici.</p>
<ul class="corr">${l.map(r => `<li><b>${esc(r.n)}</b><small>${esc(resume(r))}</small></li>`).join("")}</ul></details>`;
}
// Texte exact des rubriques 6.3 et 6.4, regroupé quand plusieurs présentations ont le même
function blocRcp(P, titre) {
  const G = new Map(), sans = [], lien = [];
  if (B) P.forEach(f => {
    const x = rcp(f);
    if (!x) { sans.push(f); return; }
    if (!x.v) { lien.push(f); return; }
    const c = JSON.stringify([x.v.map(v => [v[0], v[1], v[2], v[3], v[5]]), x.u || "", x.j]);
    if (!G.has(c)) G.set(c, { x, p: [] });
    G.get(c).p.push(f);
  });
  if (!P.length) return "";
  if (!B) return `<h3>${titre}</h3><p>${ATTENTE()}</p>`;
  const noms = L => `<ul class="corr">${L.map(f => `<li><a href="${lienFiche(f[0])}">${esc(f[1])}</a></li>`).join("")}</ul>`;
  const texte = (i, reps) => {
    const T = B.t[i]; if (!T) return "<p>Non renseigné</p>";
    if (T[0] === "¤") return `<p class="aide">Tableau du PDF :</p><pre>${esc(T.slice(1))}</pre>`;
    let h = esc(T);
    reps.forEach(r => { h = h.replace(esc(r), m => `<mark>${m}</mark>`); });
    return h.split("\n").map(l => `<p>${l}</p>`).join("");
  };
  let h = `<h3>${titre}</h3>`;
  for (const { x, p } of G.values()) {
    h += `<section class="rcp">${noms(p)}`;
    if (x.n) h += `<p class="avis"><b>À vérifier :</b> le document contient plusieurs RCP, présentation non reconnue avec certitude.</p>`;
    x.v.forEach((v, i) => {
      const r = phrases(v, mode);
      if (x.n) h += `<p><b>Texte pour :</b> ${esc(x.n[i])}</p>`;
      if (signe(v, mode, 0)) h += `<p class="avis"><b>À vérifier :</b> consignes différentes selon le contenant, le volume ou le dosage.</p>`;
      else if (signe(v, mode, 2)) h += `<p class="aide">Ce RCP couvre aussi d’autres présentations : seules les phrases de celle-ci sont surlignées.</p>`;
      if (!r.length) h += `<p class="aide">${mode === "o" ? "Aucune indication après ouverture repérée." : v[4] ? "Aucune tolérance hors du frigo repérée." : "Aucune consigne de frigo avant ouverture repérée."} Lisez le texte.</p>`;
      h += `<h4>6.3 Durée</h4>${texte(v[0], r)}<h4>6.4 Précautions</h4>${texte(v[1], r)}`;
    });
    h += `<p class="src"><a href="${x.u ? esc(pdf(x.u)) : lienFiche(p[0][0])}">Source : ${x.u ? "RCP européen (PDF), EMA" : "RCP, base publique"}${x.j ? `, ${x.j}` : ""}</a></p></section>`;
  }
  if (lien.length) h += `<section class="rcp"><p><b>RCP européen à consulter</b>, non intégré à l’outil.</p><ul class="corr">${lien.map(f => `<li>${esc(f[1])}<small><a href="${esc(pdf(rcp(f).u))}">RCP (PDF), EMA</a></small></li>`).join("")}</ul></section>`;
  if (sans.length) h += `<section class="rcp"><p><b>RCP non trouvé</b> dans la base publique :</p>${noms(sans)}</section>`;
  return h;
}
const ACTIONS = `<div class="actions"><button type="button" class="noir" data-act="imprimer">Imprimer</button><button type="button" data-act="retour">Retour aux résultats</button></div>`;
function ficheHug(r) {
  let h = `<h2 tabindex="-1">${esc(r.n)}</h2><p class="sous">${esc(molecule(r) || "Molécule : " + NR + " par les HUG")}</p>`;
  if (r.mode === "f") {
    h += `<div class="cases">${caseH("Retour au frigo possible : durée maximale hors du frigo", r.a, r.a ? "Au-delà, ne pas remettre au frigo." : "Les HUG n’indiquent pas si le retour au frigo est possible.")}
${caseH("À température ambiante : durée maximale", r.b, r.b ? "Ne pas remettre au frigo. Noter la date de sortie." : "Les HUG n’indiquent pas de délai de conservation hors du frigo.")}</div>
<p>De 15 à 25 °C, à l’abri de la lumière, dans l’emballage d’origine, sans dépasser la date d’expiration.</p>`;
    if ((r.a + r.b).includes("***")) h += `<p class="avis">*** Règle interne des HUG : 4 semaines au maximum à température ambiante pour l’insuline, même si la notice autorise plus.${/insulin/i.test(r.d) ? "" : " Leur note ne parle que d’insuline, mais le signe figure aussi sur ce produit."}</p>`;
  } else {
    h += `<div class="cases">${caseH("Après ouverture ou reconstitution", r.a, temperature(r) ? temperature(r)[0].toUpperCase() + temperature(r).slice(1) + "." : "")}</div>
<p>${{ C: "Formule avec conservateur.", SC: "Formule sans conservateur.", CI: "Conservation assurée par la formule elle-même (« conservation intrinsèque »)." }[r.c] || "Conservateur : non renseigné."} Sans dépasser la date d’expiration.</p>`;
    if (r.x) h += `<p><b>Particularités :</b> ${esc(r.x)}</p>`;
    if (r.s === "t" && /2 mois|1 semaine/.test(r.a)) h += `<p class="avis">Délai fixé par les HUG « de manière arbitraire », sauf cas particuliers, pour l’hôpital, où un tube peut servir à plusieurs personnes.</p>`;
  }
  if (r.note) h += `<p class="avis"><b>À noter :</b> ${esc(r.note)}</p>`;
  h += abreviations(r) + `<p class="avis"><b>Recommandation hospitalière suisse. Le RCP français prime.</b></p>` + source(r);
  const M = (r.m || []).slice().sort((a, b) => (a[1] > b[1]) - (a[1] < b[1]) || a[2].length - b[2].length);
  const doutes = M.filter(m => m[1] !== "m").length;
  h += M.length ? `<details class="plus"><summary>${M.length} présentation${M.length > 1 ? "s" : ""} française${M.length > 1 ? "s" : ""} rapprochée${M.length > 1 ? "s" : ""}${doutes ? `, <span class="niv">${doutes === M.length ? "" : doutes + " "}à vérifier</span>` : ""}</summary><ul class="corr">${M.map(([i, n, mot]) => `<li><span class="niv ${n}">${n === "m" ? "Même produit" : "À vérifier"}</span> <a href="${lienFiche(D.fr[i][0])}">${esc(D.fr[i][1])}</a><small>${n === "m" ? (mot.includes("nom") ? "Nom différent en France, même forme et même dosage." : "Même marque, même forme et même dosage.") : esc(mot.map(x => MOTIF[x]).join(", ")).replace(/^./, c => c.toUpperCase()) + "."}</small></li>`).join("")}</ul></details>`
    : `<p><b>Produit suisse.</b> Aucune spécialité commercialisée en France n’a pu lui être rattachée.</p>`;
  h += blocRcp(M.map(m => D.fr[m[0]]), "RCP français");
  return h + autres(r.k, r) + COMMENT + ACTIONS;
}
function ficheAbsent(m) {
  const P = m.p.filter(f => !lies[mode].has(f[0]));
  return `<h2 tabindex="-1">${esc(m.nom)}</h2><p class="sous">${esc(D.mol[m.k])}</p>
<p><b>HUG :</b> non renseigné (${(mode === "f" ? ["f"] : ["l", "t", "p"]).map(s => `<a href="${URL_HUG}${DOC[s][1]}">${{ f: "frigo", l: "liquides oraux", t: "formes topiques", p: "poudres" }[s]}</a>, ${D.dates[s]}`).join(" ; ")}).</p>
${blocRcp(P, "RCP français")}` + autres(m.k) + COMMENT + ACTIONS;
}

// ─── Événements ───
const dessiner = r => { $("fiche").innerHTML = absent(r) ? ficheAbsent(r) : ficheHug(r); };
if (!B) {
  const s = document.createElement("script"); s.src = "donnees-rcp.js";
  const suite = () => {
    if (choisi !== null) dessiner(dernier[choisi]);      // la fiche ouverte se complète, la liste aussi
    const c = choisi, f = document.activeElement && document.activeElement.dataset.i, cache = $("resultats").hidden, h = $("fiche").innerHTML;
    lister(); choisi = c; $("fiche").innerHTML = h; $("resultats").hidden = cache;
    if (f && !cache) { const b = $("resultats").querySelector(`[data-i="${f}"]`); if (b) b.focus(); }
  };
  s.onload = () => { B = RCP; suite(); }; s.onerror = () => { echec = true; suite(); };
  document.head.append(s);
}
document.querySelectorAll(".choix button").forEach(b => b.addEventListener("click", () => {
  mode = b.dataset.mode;
  document.querySelectorAll(".choix button").forEach(x => x.setAttribute("aria-pressed", x === b));
  $("saisie").hidden = false; lister(); $("q").focus();
}));
let att; $("q").addEventListener("input", () => { clearTimeout(att); att = setTimeout(lister, 120); });
$("resultats").addEventListener("click", e => {
  const f = e.target.closest("button[data-filtre]");
  if (f) { filtre = f.dataset.filtre; lister(); $("resultats").querySelector(`[data-filtre=${filtre}]`).focus(); return; }
  const b = e.target.closest("button[data-i]"); if (!b) return;
  choisi = +b.dataset.i; const r = dernier[choisi];
  dessiner(r);
  $("resultats").hidden = true; const t = $("fiche").querySelector("h2"); t.focus({ preventScroll: true }); t.scrollIntoView({ block: "start" });
});
$("fiche").addEventListener("click", e => {
  const a = e.target.dataset.act;
  if (a === "imprimer") window.print();
  if (a === "retour") { $("fiche").innerHTML = ""; $("resultats").hidden = false; const b = $("resultats").querySelector(`[data-i="${choisi}"]`); if (b) b.focus(); }
});
$("q").addEventListener("input", () => { $("resultats").hidden = false; });
document.querySelectorAll(".choix button").forEach(b => b.addEventListener("click", () => { $("resultats").hidden = false; }));
window.__cons = { chercher: (m, q) => { mode = m; return chercher(q); }, ficheHug, ficheAbsent };
})();
