"use strict";
(() => {
const D = CYTOCHROMES, $ = id => document.getElementById(id);
const BASE = "https://base-donnees-publique.medicaments.gouv.fr";
const ROLES = [["sub", "Substrat", "Substrats", "voie majeure", "voie mineure"], ["inh", "Inhibiteur", "Inhibiteurs", "puissant", "modéré"], ["ind", "Inducteur", "Inducteurs", "puissant", "modéré"]];
const norm = s => s.toLowerCase().replace(/œ/g, "oe").normalize("NFKD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9]+/g, " ").trim();
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const fort = x => x === 2 || x === 4, actif = x => x > 2;
let mode = "m", voie = -1, role = "sub", dernier = [], retour = null;
D.mol.forEach(m => { m.v = m.v || {}; m.c = m.c || []; m.ok = Object.keys(m.v).length > 0; m.N = [m.n, ...m.c].map(norm); m.S = norm(m.s || ""); });
const marques = D.fr.map(f => ({ nom: f[0], N: norm(f[0]), k: f[1], cis: f[2], nb: f[3], loc: f[4] }));

// ─── Recherche ───
function distance(a, b, max) {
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
function note(q, texte, flou) {
  if (!texte) return 0;
  if (texte === q) return 100;
  if (texte.startsWith(q)) return 90;
  const mots = texte.split(" "), t = q.split(" ");
  if (t.every(x => mots.some(m => m.startsWith(x)))) return 70;
  if (!flou || q.length < 5) return 0;
  const max = q.length < 8 ? 1 : 2;
  return t.every(x => mots.some(m => m.startsWith(x) || x.length > 4 && distance(x, m.slice(0, Math.max(x.length, Math.min(m.length, x.length + 1))), max) <= max)) ? 30 : 0;
}
function chercher(q) {
  q = norm(q);
  const passe = flou => {
    const R = [];
    D.mol.forEach((m, i) => { const v = Math.max(...m.N.map(n => note(q, n, flou)), note(q, m.S, flou) * .8); if (v) R.push([v + (m.ok ? 4 : 2), m.N[0], { mol: i }]); });
    const vus = new Set(R.map(r => r[2].mol));
    for (const b of marques) {
      // un générique qui porte le nom de sa molécule n’est pas répété quand la molécule est déjà dans la liste
      if (b.k.length === 1 && vus.has(b.k[0]) && D.mol[b.k[0]].N.some(n => b.N.startsWith(n.split(" ")[0]))) continue;
      const v = Math.max(note(q, b.N, flou), ...b.k.map(k => vus.has(k) ? 20 : 0)); if (v) R.push([v, b.N, b]);
    }
    return R.sort((a, b) => b[0] - a[0] || a[1].localeCompare(b[1])).map(r => r[2]);
  };
  const e = passe(false); return e.length ? [e, false] : [passe(true), true];
}

// ─── Affichage ───
const resume = m => m.ok ? ROLES.filter(r => m.v[r[0]]).map(r => `${r[1]} : ${D.cyp.filter((c, i) => m.v[r[0]][i]).join(", ")}`).join("<br>") : "Non renseigné par la carte";
function lister() {
  const z = $("resultats"), q = norm($("q").value); $("fiche").innerHTML = ""; z.hidden = false; dernier = [];
  if (q.length < 2) { z.innerHTML = ""; return; }
  const [R, flou] = chercher(q); dernier = R.slice(0, 25);
  if (!R.length) { z.innerHTML = `<p class="compte">Aucun résultat</p><p>Vérifiez l’orthographe ou essayez la molécule. Un nom introuvable ne veut pas dire absence d’interaction.</p>`; return; }
  z.innerHTML = `<p class="compte">${flou ? "Aucun nom exact. Noms proches : " : ""}${R.length} résultat${R.length > 1 ? "s" : ""}${R.length > 25 ? ", les 25 premiers sont affichés : précisez le nom" : ""}</p><ul class="liste">${dernier.map((r, i) => r.nom === undefined
    ? `<li><button type="button" data-i="${i}"${D.mol[r.mol].ok ? "" : ' class="vide"'}><strong>${esc(D.mol[r.mol].n)}</strong>${resume(D.mol[r.mol])}</button></li>`
    : `<li><button type="button" data-i="${i}"${r.k.some(k => D.mol[k].ok) ? "" : ' class="vide"'}><strong>${esc(r.nom)}</strong>${esc(r.k.map(k => D.mol[k].n).join(" + "))}${r.k.some(k => D.mol[k].ok) ? "" : "<br>Non renseigné par la carte"}</button></li>`).join("")}</ul>`;
}
function bloc(m, [cle, nom, , f, d]) {
  const v = m.v[cle];
  if (!v) return `<div class="case nr"><h4>${nom}</h4><p>Non indiqué par la carte</p></div>`;
  const ligne = (titre, garde) => { const l = D.cyp.map((c, i) => garde(v[i]) ? `${c}${actif(v[i]) ? " <small>(métabolite actif)</small>" : ""}` : "").filter(Boolean); return l.length ? `<dt>${titre[0].toUpperCase() + titre.slice(1)}</dt><dd>${l.join("<br>")}</dd>` : ""; };
  return `<div class="case"><h4>${nom}</h4><dl>${ligne(f, x => fort(x))}${ligne(d, x => x && !fort(x))}</dl></div>`;
}
function ficheMol(m, titre) {
  let h = titre ? `<h3>${esc(m.n)}</h3>` : "";
  if (m.c.some(c => norm(c) !== norm(m.n))) h += `<p>Nom sur la carte : « ${esc(m.c.join(" », « "))} ».</p>`;
  if (!m.ok) return h + `<p class="avis"><b>Non renseigné par la carte des HUG.</b> Cela ne veut pas dire absence d’interaction. Voir la rubrique 4.5 du RCP.</p>`;
  return h + `<div class="cases">${ROLES.map(r => bloc(m, r)).join("")}</div>`;
}
const SOURCE = `<div class="source"><p><a href="sources.html#cytochromes" target="_blank">Source : carte des HUG, mars 2020</a></p></div>`;
const ANCIEN = `<p class="avis"><b>Carte de mars 2020.</b> Une donnée plus récente peut la contredire : le RCP prime.</p>`;
const actions = r => `<div class="actions"><button type="button" class="noir" data-act="imprimer">Imprimer</button>${r ? '<button type="button" data-act="retour">Retour à la liste</button>' : ""}</div>`;
function fiche(r) {
  if (r.nom === undefined) { const m = D.mol[r.mol]; return `<h2 tabindex="-1">${esc(m.n)}</h2>${ficheMol(m)}${m.ok ? ANCIEN : ""}${SOURCE}${actions(1)}`; }
  const M = r.k.map(k => D.mol[k]);
  return `<h2 tabindex="-1">${esc(r.nom)}</h2><p><a href="${BASE}/medicament/${r.cis}/extrait">Fiche et RCP de la base publique</a>${r.nb > 1 ? ` (une des ${r.nb} présentations)` : ""}</p>
${r.loc ? `<p class="avis">${r.loc === 1 ? "Produit à usage local." : "Certaines présentations sont à usage local."} La carte ne précise pas la voie d’administration.</p>` : ""}${M.length > 1 ? "<p>Une fiche par molécule :</p>" : ""}${M.map(m => ficheMol(m, 1)).join("")}${M.some(m => m.ok) ? ANCIEN : ""}${SOURCE}${actions(1)}`;
}
function ouvrir(r, b) {
  retour = b; $("fiche").innerHTML = fiche(r); $("resultats").hidden = true;
  const t = $("fiche").querySelector("h2"); t.focus({ preventScroll: true }); t.scrollIntoView({ block: "start" });
}
const groupes = (v, cle) => { const R = D.mol.map((m, i) => [m, i, m.v[cle] ? m.v[cle][v] : 0]).filter(x => x[2]).sort((a, b) => a[0].N[0].localeCompare(b[0].N[0])); return [R.filter(x => fort(x[2])), R.filter(x => !fort(x[2]))]; };
function parCyp() {
  const z = $("resultats"); $("fiche").innerHTML = ""; z.hidden = false;
  $("voies").innerHTML = D.cyp.map((c, i) => `<button type="button" data-v="${i}" aria-pressed="${i === voie}">${c}</button>`).join("");
  $("roles").innerHTML = voie < 0 ? "" : ROLES.map(r => `<button type="button" data-r="${r[0]}" aria-pressed="${r[0] === role}">${r[2]}<br>(${groupes(voie, r[0]).flat().length})</button>`).join("");
  if (voie < 0) { z.innerHTML = "<p>Choisissez un cytochrome ou la P-glycoprotéine (Pgp).</p>"; return; }
  const r = ROLES.find(x => x[0] === role), G = groupes(voie, role); dernier = G.flat().map(x => ({ mol: x[1] })); let n = 0;
  z.innerHTML = `<h2>${r[2]} ${D.cyp[voie] === "Pgp" ? "de la" : "du"} ${D.cyp[voie]}</h2>` + (dernier.length ? G.map((g, j) => g.length ? `<h3>${r[3 + j]}${role === "sub" || g.length < 2 ? "" : "s"} (${g.length})</h3><ul class="liste serre">${g.map(x =>
    `<li><button type="button" data-i="${n++}"><strong>${esc(x[0].n)}</strong>${actif(x[2]) ? "<small>métabolite actif</small>" : ""}</button></li>`).join("")}</ul>` : "").join("") : "<p>Aucun nom indiqué par la carte.</p>")
    + `<p class="avis"><b>Liste non exhaustive, carte de mars 2020.</b> Un nom absent ne veut pas dire absence d’interaction.</p>${SOURCE}${actions(0)}`;
}

// ─── Événements ───
document.querySelectorAll(".choix button").forEach(b => b.addEventListener("click", () => {
  mode = b.dataset.mode; document.querySelectorAll(".choix button").forEach(x => x.setAttribute("aria-pressed", x === b));
  $("parmed").hidden = mode !== "m"; $("parcyp").hidden = mode !== "c"; mode === "m" ? (lister(), $("q").focus()) : parCyp();
}));
let att; $("q").addEventListener("input", () => { clearTimeout(att); att = setTimeout(lister, 120); });
$("parcyp").addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b) return;
  const s = b.dataset.v !== undefined ? (voie = +b.dataset.v, `[data-v="${voie}"]`) : (role = b.dataset.r, `[data-r="${role}"]`);
  parCyp(); $("parcyp").querySelector(s).focus();
});
document.querySelector(".cyto").addEventListener("click", e => {
  const a = e.target.dataset.act, b = e.target.closest("button[data-i]");
  if (b) ouvrir(dernier[+b.dataset.i], b);
  if (a === "imprimer") window.print();
  if (a === "retour") { $("fiche").innerHTML = ""; $("resultats").hidden = false; retour.focus(); retour.scrollIntoView({ block: "center" }); }
});
window.__cyto = { chercher, fiche, groupes, marques };
})();
