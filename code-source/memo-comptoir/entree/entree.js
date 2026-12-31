// Fenêtre d'entrée : simple déclaration, à chaque nouvelle visite.
// La réponse reste dans l'onglet (sessionStorage) : effacée à sa fermeture, jamais envoyée.
"use strict";
(() => {
  const CLE = "memo-comptoir-professionnel";
  const fenetre = document.getElementById("entree");
  let confirme = false;
  try { confirme = sessionStorage.getItem(CLE) === "oui"; } catch { /* stockage refusé : on demande à chaque page */ }
  if (confirme || !fenetre.showModal) return;
  fenetre.showModal();
  document.getElementById("entree-oui").addEventListener("click", () => {
    confirme = true;
    try { sessionStorage.setItem(CLE, "oui"); } catch { /* idem */ }
    fenetre.close();
  });
  // Échap ne vaut pas confirmation
  fenetre.addEventListener("cancel", e => e.preventDefault());
  fenetre.addEventListener("close", () => { if (!confirme) fenetre.showModal(); });
})();
