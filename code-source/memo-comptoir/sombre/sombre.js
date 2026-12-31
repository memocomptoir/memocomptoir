// Apparence, en haut de page : soleil (jour), curseur au milieu (auto), lune (nuit).
// Auto suit le réglage de l'appareil.
// Seul le choix Jour ou Nuit est gardé, dans le navigateur (localStorage). Il n'est jamais envoyé.
"use strict";
(() => {
  const CLE = "memo-comptoir-apparence";
  const MEDIAS = { auto: "screen and (prefers-color-scheme: dark)", jour: "not all", nuit: "screen" };
  const picto = d => `<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
  const BOUTONS = [
    ["jour", "Mode jour", picto('<circle cx="12" cy="12" r="4.2"/><path d="M12 2.2v2.3M12 19.5v2.3M2.2 12h2.3M19.5 12h2.3M5.1 5.1l1.6 1.6M17.3 17.3l1.6 1.6M5.1 18.9l1.6-1.6M17.3 6.7l1.6-1.6"/>')],
    ["auto", "Mode automatique, selon l’appareil", '<span class="curseur"></span>'],
    ["nuit", "Mode nuit", picto('<path d="M20.2 14.6A8.6 8.6 0 1 1 9.4 3.8a6.9 6.9 0 0 0 10.8 10.8z"/>')],
  ];
  const feuille = document.getElementById("sombre");
  let choix = "auto";
  try { choix = localStorage.getItem(CLE); } catch { /* stockage refusé : auto */ }
  let groupe;
  const appliquer = () => {
    if (!Object.hasOwn(MEDIAS, choix)) choix = "auto";
    feuille.media = MEDIAS[choix];
    if (!groupe) return;
    groupe.dataset.choix = choix;
    for (const b of groupe.children) b.setAttribute("aria-pressed", b.value === choix);
  };
  appliquer();
  // Choix fait dans un autre onglet
  addEventListener("storage", e => { if (e.key === CLE || e.key === null) { choix = e.newValue; appliquer(); } });
  document.addEventListener("DOMContentLoaded", () => {
    groupe = document.createElement("div");
    groupe.className = "apparence";
    groupe.setAttribute("role", "group");
    groupe.setAttribute("aria-label", "Apparence du site");
    for (const [valeur, nom, dessin] of BOUTONS) {
      const b = document.createElement("button");
      b.type = "button";
      b.value = valeur;
      b.title = nom;
      b.setAttribute("aria-label", nom);
      b.innerHTML = dessin;
      b.addEventListener("click", () => {
        // Toucher le curseur déjà sur auto bascule vers l'autre apparence
        choix = valeur !== "auto" || choix !== "auto" ? valeur
          : matchMedia("(prefers-color-scheme: dark)").matches ? "jour" : "nuit";
        try { choix === "auto" ? localStorage.removeItem(CLE) : localStorage.setItem(CLE, choix); } catch { /* idem */ }
        appliquer();
      });
      groupe.append(b);
    }
    document.querySelector("body > header").append(groupe);
    appliquer();
  });
})();
