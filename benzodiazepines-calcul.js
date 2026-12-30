"use strict";
// Calcul de réduction de la fiche patient. Mis en ligne à la demande de l'éditeur le 30/12/2026.
// Doses proposées, modifiables, à valider par le prescripteur. Rien n'est enregistré ni envoyé.
// Tout est compté en quarts d'unité entiers ; la dose de départ est la somme des prises.
const CALCUL = (() => {
  const OM = ["OMéDIT Grand Est, septembre 2024", "https://www.omedit-grand-est.ars.sante.fr/media/128881/download"];
  // [part retirée à chaque étape = 1/n de la dose de départ, durée d'une étape en semaines, libellé, true = fraction de l'OMéDIT]
  // Arrêt après (n - 1) x durée : toujours 8 à 12 semaines, durée citée par l'OMéDIT d'après la HAS.
  const REP = [[7, 2, "12 semaines : baisses plus petites, toutes les 2 semaines", false], 
    [4, 4, "12 semaines : un quart en moins toutes les 4 semaines", true], [4, 3, "9 semaines : un quart en moins toutes les 3 semaines", true],
    [5, 2, "8 semaines : baisses plus petites, toutes les 2 semaines", false]];
  // Plus petite fraction possible, en quarts, lue dans la dénomination officielle. 0 = pas de calcul.
  function pas(nom) {
    const f = nom.toLowerCase();
    if (/quadris[ée]cable/.test(f)) return 1;
    if (/comprim[ée].*s[ée]cable/.test(f)) return 2;
    if (/comprim[ée]|g[ée]lule/.test(f)) return 4;
    return 0;
  }
  // prises : quarts par prise. Retire à chaque étape un pas à la prise la plus en avance sur sa part de départ
  // (à égalité : midi, matin, soir, coucher). Règle de l'outil, sans source publiée.
  const ORDRE = [1, 0, 2, 3];
  function repartir(prises, avant, total, p) {
    const T = prises.reduce((a, b) => a + b, 0), r = [...avant]; let s = r.reduce((a, b) => a + b, 0);
    while (s > total) {
      const i = ORDRE.filter(i => r[i] > 0).sort((a, b) => (r[b] * T - prises[b] * total) - (r[a] * T - prises[a] * total))[0];
      const q = Math.min(p, r[i], s - total); r[i] -= q; s -= q;
    }
    return r;
  }
  function etapes(prises, p, n, arrondi) {
    const T = prises.reduce((a, b) => a + b, 0), E = []; let avant = T, rep = prises;
    for (let i = 1; i <= n; i++) {
      const num = T * (n - i), bas = Math.floor(num / (n * p)) * p, reste = num - bas * n;     // théorique = num / n
      let v = reste === 0 ? bas : arrondi === "haut" ? bas + p : (2 * reste >= n * p ? bas + p : bas);
      v = Math.min(v, avant);
      rep = repartir(prises, rep, v, p);
      E.push({ i, theo: num / n, v, baisse: (avant - v) / T, r: rep }); avant = v;
    }
    return E;
  }
  return { OM, REP, pas, etapes, repartir };
})();
(() => {
  const D = BENZO, $ = id => document.getElementById(id), P = ["Matin", "Midi", "Soir", "Coucher"];
  const fr = q => { const e = Math.floor(q / 4), r = ["", "1/4", "1/2", "3/4"][q % 4]; return e && r ? `${e} ${r}` : e ? String(e) : r || "0"; };
  const dec = x => x.toLocaleString("fr-FR", { maximumFractionDigits: 2 });
  // « 1 cp + 1/2 cp » : plus lisible pour le patient que « 1 1/2 »
  const u = q => { const e = Math.floor(q / 4), r = ["", "1/4", "1/2", "3/4"][q % 4], n = /g[ée]lule/i.test(prod) ? "gél." : "cp"; return [e && `${e} ${n}`, r && `${r} ${n}`].filter(Boolean).join(" + ").replace(/(\d) /g, "$1\u00a0"); };
  const texte = (r, sep) => r.map((q, i) => q ? `${P[i]} : ${u(q)}` : "").filter(Boolean).join(sep) || "Arrêt";
  const panneau = () => {
    const pa = $("patient"); if (!$("fMed") || $("calc")) return;
    const d = document.createElement("div"); d.className = "calc"; d.id = "calc";
    pa.querySelector(".champs").after(d);
    const m = document.createElement("p"); m.className = "aValider"; m.id = "aValider"; m.hidden = true; m.textContent = "Doses proposées par calcul, à valider par le prescripteur.";
    pa.querySelector(".feuille table").before(m);
    fait = false;
    ["fMed", "fDebut"].forEach(i => $(i).addEventListener("change", i === "fMed" ? forme : () => $("calcul") && fait && lancer()));
    $("fDuree").addEventListener("change", () => { if (fait) { effacer(); $("cMsg").textContent = "Durée changée : relancez le calcul."; } });
    forme();
  };
  let fait = false, prod = null, p = 0;
  const lignes = () => [...$("patient").querySelectorAll(".feuille tbody tr")];
  function nbLignes(n) {
    const tb = $("patient").querySelector(".feuille tbody");
    while (tb.rows.length > n) tb.lastElementChild.remove();
    while (tb.rows.length < n) { const c = tb.rows[0].cloneNode(true), k = tb.rows.length + 1; c.querySelectorAll("input,textarea").forEach(i => { i.rows = 1; i.value = ""; i.setAttribute("aria-label", i.dataset.c + ", palier " + k); }); tb.append(c); }
  }
  function effacer() {
    if (fait) { nbLignes(7); lignes().forEach(l => l.querySelectorAll("input,textarea").forEach(i => { i.rows = 1; i.value = ""; })); $("fPoso").value = ""; $("fPoso").oninput(); }
    fait = false; $("aValider").hidden = true; if ($("cRes")) $("cRes").innerHTML = "";
  }
  function forme() {
    effacer();
    const [k, c] = $("fMed").value.split("|"), x = D.mol.find(y => y.k === k); prod = c ? x.p.find(y => y[0] === c)[1] : null; p = prod ? CALCUL.pas(prod) : 0;
    const non = !k ? "Choisissez d’abord le médicament." : !c ? "Choisissez une présentation avec son dosage : la fraction possible du comprimé en dépend."
      : x.e ? `${x.n} peut traiter une épilepsie : pas de calcul.` : !p ? "Pas de calcul pour les solutions et suspensions buvables." : "";
    const regle = "<p><b>Doses proposées par calcul, modifiables, à valider par le prescripteur.</b></p>";
    if (non) { $("calc").innerHTML = `<h3>Proposer une réduction</h3><p>${non}</p>`; return; }
    const opts = `<option value="0">0</option>` + Array.from({ length: 24 / p }, (_, i) => (i + 1) * p).map(q => `<option value="${q}">${fr(q)}</option>`).join("");
    $("calc").innerHTML = `<h3>Proposer une réduction</h3>
${regle}<p>Dose actuelle, en ${/g[ée]lule/i.test(prod) ? "gélules" : "comprimés"} par prise. ${{ 1: "Comprimé quadrisécable : quarts possibles.", 2: "Comprimé sécable : moitiés possibles.", 4: "Présentation non déclarée sécable : unités entières seulement." }[p]}</p>
<div class="prises">${P.map((n, i) => `<p><label for="c${i}">${n}</label><select id="c${i}">${opts}</select></p>`).join("")}</div>
<div class="reg"><p><label for="cRep">Durée jusqu’à l’arrêt</label><select id="cRep">${CALCUL.REP.map((r, i) => `<option value="${i}">${r[2]}</option>`).join("")}</select></p>
<p><label for="cArr">Arrondi</label><select id="cArr"><option value="haut">Au-dessus : jamais moins que la dose théorique</option><option value="pres">Au plus proche</option></select></p></div>
<div class="actions"><button type="button" class="noir" id="calcul">Proposer la décroissance</button></div><p id="cMsg" role="status" class="fort"></p><div id="cRes"></div>`;
    $("calcul").onclick = lancer;
    ["c0", "c1", "c2", "c3", "cRep", "cArr"].forEach(i => { $(i).onchange = () => { if (fait) { effacer(); $("cMsg").textContent = "Saisie changée : relancez le calcul."; } }; });
  }
  function lancer() {
    const prises = P.map((_, i) => +$("c" + i).value), T = prises.reduce((a, b) => a + b, 0);
    if (!T) { $("cMsg").textContent = "Indiquez la dose d’au moins une prise."; return; }
    effacer(); $("cMsg").textContent = "";
    const src = CALCUL.OM, [n, sem, lib, om] = CALCUL.REP[+$("cRep").value], E = CALCUL.etapes(prises, p, n, $("cArr").value);
    const mg = (g => g ? parseFloat(g[1].replace(",", ".")) : /^HAVLANE/.test(prod) ? 1 : null)(prod.match(/([\d,]+) mg/)), enMg = q => mg === null ? "" : ` (${dec(q / 4 * mg)} mg)`;
    // Étapes sans changement possible : réunies avec la précédente
    const G = []; E.forEach(e => { const d = G[G.length - 1]; if (d && d.v === e.v) d.duree++; else G.push({ ...e, duree: 1 }); });
    const plate = G[0].v === T, fortes = E.filter(e => e.baisse > .2501).map(e => e.i);
    if (G.length === 2 && plate) {             // aucune baisse possible avant l'arrêt : pas de proposition
      $("cRes").innerHTML = `<p class="avis"><b>Pas de proposition : dose trop faible pour ce dosage.</b> Aucune baisse n’est possible avant l’arrêt. Le prescripteur peut choisir un autre dosage ou une autre forme.</p>`; return;
    }
    $("cRes").innerHTML = `<table><thead><tr><th scope="col">Étape</th><th scope="col">Dose théorique par jour</th><th scope="col">Dose proposée par jour</th><th scope="col">Baisse réelle</th></tr></thead><tbody>${E.map(e => `<tr><td>${e.i}</td><td>${dec(e.theo / 4)}${enMg(e.theo)}</td><td class="fort">${e.v ? fr(e.v) + enMg(e.v) : "Arrêt"}</td><td>${e.baisse ? dec(Math.round(e.baisse * 1000) / 10) + " %" + (e.baisse > .2501 ? " <b>plus d’un quart</b>" : "") : "aucune"}</td></tr>`).join("")}</tbody></table>
<p class="fort">Arrêt complet après ${G.slice(0, -1).reduce((t, g) => t + g.duree, 0) * sem} semaines.</p>
${plate ? `<p class="avis"><b>Étape 1 : dose inchangée.</b></p>` : ""}
${fortes.length ? `<p class="avis"><b>Baisse de plus d’un quart : étape${fortes.length > 1 ? "s" : ""} ${fortes.join(" et ")}.</b></p>` : ""}
<details><summary>Comment c’est calculé</summary>
<p>Départ : ${fr(T)}${enMg(T)} par jour. Baisse en % de la dose de départ.</p>
<p>${om ? "Repère suivi" : "Repère"} : <a href="${src[1]}">${src[0]}</a>, un quart de la posologie toutes les 2 à 4 semaines, avec un arrêt sur 8 à 12 semaines, parfois plus.${om ? "" : " Les baisses plus petites, à intervalles réguliers, sont une répartition de l’outil : l’OMéDIT ne donne pas cette fraction."} Si la fin est difficile, il conseille de garder plus longtemps la dose en cours.</p>
${plate ? `<p>La première étape ne change pas la dose : la fraction prévue est plus petite que ce que permet cette présentation.</p>` : ""}
${fortes.length ? `<p>Le dosage ne permet pas de suivre exactement ce repère. Un autre dosage peut être nécessaire : le prescripteur décide.</p>` : ""}
<p>Deux choix viennent de l’outil et non des recommandations : la baisse est comptée sur la dose de départ, et la prise réduite en premier est celle de midi à égalité. Les doses du tableau restent modifiables. L’outil ne vérifie ni la dose maximale ni l’état du patient.</p>
<p>Repère non retenu : le NICE britannique. Son <a href="https://www.nice.org.uk/guidance/ng215">guide NG215</a> demande une réduction lente, proportionnée à la dose, plus faible quand la dose baisse.</p></details>`;
    $("fPoso").value = texte(prises, " ; "); $("fPoso").oninput();
    nbLignes(Math.max(5, G.length));
    $("fDuree").value = String(sem);
    const dv = $("fDebut").value, L = lignes(); let deb = 0;
    const jour = i => { const [a, mo, j] = dv.split("-").map(Number); return new Date(a, mo - 1, j + i).toLocaleDateString("fr-FR", { day: "2-digit", month: "2-digit", year: "2-digit" }); };
    L.forEach(l => l.querySelectorAll("input,textarea").forEach(i => { i.rows = 1; i.value = ""; }));
    G.forEach((g, i) => {
      const q = c => L[i].querySelector(`[data-c="${c}"]`), fin = deb + g.duree * sem * 7;
      if (dv) { q("Du").value = jour(deb); if (g.v) q("Au").value = jour(fin - 1); }
      const z = q("Dose à prendre"); z.value = texte(g.r, "\n"); z.rows = z.value.split("\n").length; deb = fin;
    });
    if (!dv) $("cMsg").textContent = "Indiquez le début de la première étape pour remplir les dates.";
    fait = true; $("aValider").hidden = false;
  }
  new MutationObserver(panneau).observe($("patient"), { childList: true });
})();
