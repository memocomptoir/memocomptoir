// Apparence Auto / Jour / Nuit, en haut de page. Auto suit le réglage de l'appareil.
// Seul le choix Jour ou Nuit est gardé, dans le navigateur (localStorage). Il n'est jamais envoyé.
"use strict";
(() => {
  const CLE = "memo-comptoir-apparence";
  const MEDIAS = { auto: "screen and (prefers-color-scheme: dark)", jour: "not all", nuit: "screen" };
  const feuille = document.getElementById("sombre");
  let choix = "auto";
  try { choix = localStorage.getItem(CLE); } catch { /* stockage refusé : auto */ }
  let groupe;
  const appliquer = () => {
    if (!Object.hasOwn(MEDIAS, choix)) choix = "auto";
    feuille.media = MEDIAS[choix];
    if (groupe) for (const b of groupe.children) b.setAttribute("aria-pressed", b.value === choix);
  };
  appliquer();
  // Choix fait dans un autre onglet
  addEventListener("storage", e => { if (e.key === CLE || e.key === null) { choix = e.newValue; appliquer(); } });
  document.addEventListener("DOMContentLoaded", () => {
    groupe = document.createElement("div");
    groupe.className = "apparence";
    groupe.setAttribute("role", "group");
    groupe.setAttribute("aria-label", "Apparence du site");
    for (const [valeur, nom] of [["auto", "Auto"], ["jour", "Jour"], ["nuit", "Nuit"]]) {
      const b = document.createElement("button");
      b.type = "button";
      b.value = valeur;
      b.textContent = nom;
      b.addEventListener("click", () => {
        choix = valeur;
        try { valeur === "auto" ? localStorage.removeItem(CLE) : localStorage.setItem(CLE, valeur); } catch { /* idem */ }
        appliquer();
      });
      groupe.append(b);
    }
    document.querySelector("body > header").append(groupe);
    appliquer();
  });
})();
