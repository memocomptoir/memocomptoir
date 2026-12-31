/* Écrasables : recherche dans la liste OMéDIT. Tout se passe dans le navigateur, rien n'est envoyé ni enregistré. */
(function () {
  "use strict";
  const D = ECRASABLES, $ = id => document.getElementById(id), MAX = 15;
  // Même écriture partout : sans accent, « L.P. » = LP, « 1 g » = 1000, « 0.5 » = 0,5, chiffres et lettres séparés
  const norm = s => (" " + s.replace(/œ/gi, "oe").replace(/[’'"]/g, " ").replace(/µ/g, "u").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toUpperCase()
    .replace(/\bL\.\s?P\.?(?![A-Z])/g, " LP ").replace(/(\d) (?=000\b)/g, "$1").replace(/(\d)\.(\d)/g, "$1,$2")
    .replace(/(\d+(?:,\d+)?) ?G(?:RAMMES?)?\b/g, (_, x) => " " + String(parseFloat(x.replace(",", ".")) * 1000).replace(".", ",") + " ")
    .replace(/(\d)(?=[A-Z])/g, "$1 ").replace(/([A-Z])(?=\d)/g, "$1 ").replace(/,(?!\d)|(?<!\d),/g, " ").replace(/[^A-Z0-9,]+/g, " ") + " ").replace(/\s+/g, " ");
  const VIDES = new Set(["MG", "MICROGRAMME", "MICROGRAMMES", "UG", "ET", "DE", "D", "L", "LE", "LA"]);
  const CODES = { E: ["Écrasement possible", "oui"], NE: ["Ne pas écraser ni croquer", "non"], O: ["Ouverture possible", "oui"], NO: ["Ne pas ouvrir", "non"],
    "O, NE": ["Ouverture possible, ne pas écraser le contenu", "mi"], D: ["Délitement possible", "oui"] };
  const PICTO = { oui: '<circle cx="24" cy="24" r="20"/><path d="M14 25l7 7 13-15"/>', non: '<circle cx="24" cy="24" r="20"/><path d="M16 16l16 16M32 16L16 32"/>',
    mi: '<path d="M24 5l21 37H3z"/><path d="M24 18v11M24 35v1"/>', nr: '<circle cx="24" cy="24" r="20"/><path d="M18 19a6 6 0 1 1 9 5c-2 1.500-3 2.500-3 5M24 35v1"/>' };
  const AVEC = { E: "eau", J: "jus d’orange", L: "lait", C: "compote", Y: "yaourt" };
  const el = (b, a, ...e) => { const n = document.createElement(b); Object.assign(n, a || {}); n.append(...e.filter(x => x != null)); return n; };
  document.querySelectorAll("[data-v]").forEach(e => { e.textContent = D.v[e.dataset.v]; });

  // ─── Index ───
  const SUBS = D.s.map(norm), PROD = D.p.map(p => norm(p[0]) + SUBS[p[2]]), NOMS = D.p.map(p => norm(p[0]));
  const parLigne = D.o.map(() => []);
  D.p.forEach((p, i) => { if (Array.isArray(p[3])) p[3].forEach(l => parLigne[l].push(i)); });
  const marques = o => (o.l.match(/\(([^)]*)\)/g) || []).map(x => x.slice(1, -1).trim()).join(", ");
  const LIGNES = D.o.map(o => norm(o.l + " " + o.f)), TYPE = D.o.map(o => /comprim/i.test(o.f) ? "C" : /g[ée]lule|capsule/i.test(o.f) ? "G" : "");
  const FORMEP = D.p.map(p => /comprim/i.test(p[0]) ? "C" : /g[ée]lule|capsule/i.test(p[0]) ? "G" : "");

  function chercher(texte, f) {
    const mots = norm(texte).trim().split(" ").filter(m => m && !VIDES.has(m));
    if (mots.join("").length < 2) return null;
    const noms = mots.filter(m => !/^\d/.test(m)), nbs = mots.filter(m => /^\d/.test(m));
    const debut = (t, m) => t.includes(" " + m), exact = (t, m) => t.includes(" " + m + " ");
    let L = D.o.map((_, i) => i).filter(i => !f || TYPE[i] === f), P = D.p.map((_, i) => i).filter(i => !f || FORMEP[i] === f);
    const parNom = i => noms.every(m => debut(LIGNES[i], m));
    P = P.filter(i => noms.every(m => debut(PROD[i], m)));
    // Un dosage est cherché exactement ; à défaut seulement (saisie en cours), par ses premiers chiffres
    let test = exact;
    if (nbs.length && ![...L.filter(parNom).map(i => LIGNES[i]), ...P.map(i => NOMS[i])].some(t => nbs.every(m => exact(t, m)))) test = debut;
    P = P.filter(i => nbs.every(m => test(NOMS[i], m)));
    const vus = new Map(); P.forEach(i => { if (Array.isArray(D.p[i][3])) D.p[i][3].forEach(l => vus.set(l, (vus.get(l) || []).concat(i))); });
    L = L.filter(i => (parNom(i) && nbs.every(m => test(LIGNES[i], m))) || vus.has(i));
    const premier = noms[0] || nbs[0];
    const note = i => { const o = D.o[i], t = LIGNES[i], nomLigne = t.startsWith(" " + premier) || norm(marques(o)).startsWith(" " + premier);
      return (nomLigne ? 0 : debut(t, premier) ? 2 : 4) + 1.5 * (o.l.split("(")[0].split(" / ").length - 1); };
    // Mot saisi en entier : les lignes qui le portent passent devant celles dont un nom commence seulement ainsi (Levothyrox / lévothyroxine)
    const entier = t => noms.every(m => exact(t, m));
    const produitsEntiers = new Set(P.filter(i => entier(PROD[i])));
    const juste = new Set(noms.length ? L.filter(i => entier(LIGNES[i]) || (vus.get(i) || []).some(k => entier(NOMS[k]))) : L);
    if (produitsEntiers.size) vus.forEach((v, l) => vus.set(l, v.filter(k => produitsEntiers.has(k))));
    L = L.map(i => [note(i) + (juste.has(i) ? 0 : 100), i]).sort((a, b) => a[0] - b[0] || a[1] - b[1]).map(x => x[1]);
    return { L, vus, proches: juste.size ? juste.size : L.length, sans: P.filter(i => !Array.isArray(D.p[i][3])) };
  }

  // ─── Affichage : les mots de la liste, jamais interprétés ───
  function produit(i, avecReserve) {
    const p = D.p[i];
    return el("li", {}, el("a", { href: "https://base-donnees-publique.medicaments.gouv.fr/medicament/" + p[1] + "/extrait", target: "_blank", rel: "noopener noreferrer" }, p[0]), avecReserve || "");
  }
  function carte(i, trouves) {
    const o = D.o[i], [texte, cl] = CODES[o.m] || ["Non renseigné", "nr"], m = marques(o), gen = /^g[ée]n[ée]riques$/i.test(m);
    const pic = document.createElement("template"); pic.innerHTML = '<svg viewBox="0 0 48 48" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round">' + PICTO[cl] + "</svg>";
    const p = (t, v, c) => v ? el("p", { className: c || "" }, el("strong", {}, t), v) : null;
    const dl = el("dl"), ajout = (t, v) => { if (v) dl.append(el("dt", {}, t), el("dd", {}, v)); };
    const j = o.j || "", avec = j.split(/[ ,]+/).map(c => AVEC[c]).filter(Boolean).join(", ");
    ajout("Prise possible avec", avec + (/V/.test(j) ? (avec ? ". " : "") + "Prise immédiate après préparation" : ""));
    ajout("Informations RCP, notice et Thériaque", o.i); if (cl !== "nr") ajout("Réponse du laboratoire", o.n); ajout("Goût", o.g ? "Désagréable" : "");
    const tous = parLigne[i], cites = tous.filter(k => D.p[k][4]), autres = tous.filter(k => !D.p[k][4]);
    const reserve = cl === "nr" ? (m && !gen ? "Ligne portant sur " + m + "." : null) : !m ? "La liste ne nomme pas de marque." : gen ? "Information établie pour des génériques, sans nom de laboratoire. À vérifier pour votre produit."
      : autres.length || !tous.length ? "Information établie pour " + m + ". Autre marque ou générique : à vérifier pour ce produit." : "Information établie pour " + m + ".";
    // Produits cherchés par leur nom et non cités par la liste : on les nomme
    const nommes = trouves.filter(k => !D.p[k][4]);
    return el("article", { className: "ligne " + cl },
      el("p", { className: "rep" }, pic.content.firstChild, texte),
      el("div", { className: "corps" },
        el("h2", {}, o.l.replace(/\s*\n\s*(?=\()/g, " "), el("small", {}, o.f)),
        cl === "nr" ? p(o.m === "?" ? "Réponse du laboratoire attendue : " : "La liste ne donne pas de code. Réponse du laboratoire : ", (o.n || "non renseigné").replace(/^En attente \((.*)\)$/, "$1")) : null,
        nommes.length && nommes.length <= 3 && nommes.length < tous.length ? p("À vérifier pour ce produit : ", nommes.map(k => D.p[k][0]).join(" ; ")) : null,
        p(cl === "nr" ? "Avis cité : " : "Autre avis cité : ", o.a, "autre"), p("CMR : ", o.c, "autre"),
        reserve ? el("p", {}, reserve) : null,
        p("Autres formes : ", /^non$/i.test(o.alt || "") ? "aucune citée" : o.alt || "non renseigné"),
        dl.children.length ? el("details", {}, el("summary", {}, "Détails de la liste"), dl) : null,
        tous.length ? el("details", {}, el("summary", {}, tous.length > 1 ? tous.length + " produits rapprochés" : "1 produit rapproché"),
          el("ul", { className: "produits" }, ...cites.map(k => produit(k)), ...autres.map(k => produit(k, " · à vérifier")))) : el("p", { className: "petit" }, "Aucun produit commercialisé n’a été rapproché de cette ligne."),
        el("p", { className: "petit" }, el("a", { href: "https://www.omedit-normandie.fr/boite-a-outils/bon-usage/liste-des-medicaments-ecrasables/liste-des-medicaments-ecrasables,3184,3511.html", target: "_blank", rel: "noopener noreferrer" },
          "Source : OMéDIT Normandie / SFPC, " + o.d), o.s ? ". Origine : " + o.s : "")));
  }
  function sansReponse(liste, ouvert) {
    const a = liste.filter(i => D.p[i][3] === 1), b = liste.filter(i => D.p[i][3] === 0);
    const bloc = (l, t) => l.length ? [el("p", {}, t), el("ul", { className: "produits" }, ...l.slice(0, 60).map(i => produit(i))), l.length > 60 ? el("p", { className: "petit" }, l.length - 60 + " autres. Précisez le nom ou le dosage.") : null] : [];
    return el("details", { className: "sans", open: ouvert }, el("summary", {}, "Non renseigné : " + liste.length + (liste.length > 1 ? " produits" : " produit")),
      ...bloc(a, "Aucune ligne de la liste ne correspond à la fois à la molécule, au dosage et à la forme :"),
      ...bloc(b, "Forme que la liste ne couvre pas (effervescente, orodispersible, dispersible, à croquer, à sucer, liquide, en poudre…) :"));
  }

  const q = $("q"), res = $("resultats"), compte = $("compte"); let filtre = "", tout = false;
  function montrer() {
    const r = chercher(q.value, filtre); $("aide").hidden = !!r;
    if (!r) { res.replaceChildren(); compte.textContent = ""; return; }
    const n = r.L.length, vue = tout ? r.L : r.L.slice(0, MAX), noeuds = vue.map(i => carte(i, r.vus.get(i) || []));
    if (r.proches < vue.length) noeuds.splice(r.proches, 0, el("h2", { className: "proches" }, "Noms proches, à ne pas confondre"));
    if (n > vue.length) noeuds.push(el("p", {}, el("button", { type: "button", className: "plus", onclick: () => { tout = true; montrer(); } }, "Voir les " + (n - vue.length) + " autres")));
    if (r.sans.length) { const s = sansReponse(r.sans, !n); if (n) noeuds.push(s); else noeuds.unshift(s); }
    compte.textContent = n ? n + (n > 1 ? " réponses dans la liste" : " réponse dans la liste") : r.sans.length ? "Aucune réponse dans la liste" : "Aucun médicament par voie orale trouvé. Vérifiez l’orthographe" + (filtre ? " ou le filtre de forme." : ".");
    res.replaceChildren(...noeuds);
  }
  let t; q.addEventListener("input", () => { tout = false; clearTimeout(t); t = setTimeout(montrer, 80); });
  document.querySelectorAll(".ecras .filtres button").forEach(b => b.addEventListener("click", () => {
    filtre = b.dataset.f; tout = false; document.querySelectorAll(".ecras .filtres button").forEach(x => x.setAttribute("aria-pressed", x === b)); montrer();
  }));
  if (q.value) montrer();
})();
