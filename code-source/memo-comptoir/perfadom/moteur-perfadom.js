"use strict";
// ═══ MOTEUR PERFADOM : gravité et entretien intercure ═══
// Logique pure : aucun affichage, aucun tarif, aucune donnée patient.
// Sources :
//  [OMéDIT] OMéDIT Île-de-France, « La perfusion à domicile et sa facturation Perfadom », cas pratique p. 12
//  [AM]     Assurance maladie, fiche PS07-16/213 « LPP : nomenclature des perfusions à domicile »
//  [CIR]    Circulaire CNAM CIR-3/2022
//  [LPP]    Nomenclature de la LPP, perfusion à domicile, reproduite par la HAS en mai 2025 (rapport, annexe 2, p. 45 à 72)
const REGLES_A_JOUR_AU = "31/12/2026";

const FORFAITS = {
  6:  { nom: "Perfadom 6",  code: "1172619", label: "Installation et suivi" },
  17: { nom: "Perfadom 17", code: "1185160", label: "Consommables, à la perfusion" },
  18: { nom: "Perfadom 18", code: "1121326", label: "Consommables, semaine à 1 par jour" },
  19: { nom: "Perfadom 19", code: "1143279", label: "Consommables, semaine à 2 par jour" },
  20: { nom: "Perfadom 20", code: "1153616", label: "Consommables, semaine à plus de 2 par jour" },
  21: { nom: "Perfadom 21", code: "1103392", label: "Entretien, voie centrale hors PICC line" },
  22: { nom: "Perfadom 22", code: "1170419", label: "Entretien, PICC line" },
};

const PERIODE = 7;             // facturation par 7 jours, à terme échu [AM p. 2]
const MAX_PERF_JOUR = 3;       // gravité seule [AM p. 5]
const LIMITE_P17 = 15, FENETRE_P17 = 28; // Perfadom 17 : moins de 15 perfusions sur 28 jours [LPP p. 56 et 71]
const PAUSE = 7;               // 7 jours ou plus entre deux perfusions : nouvelle période [AM p. 2]
const DELAI_NOUVELLE_CURE = 42; // 6 semaines avant un nouveau Perfadom 6 [CIR]

// Perfusions sur 7 jours → [forfait hebdomadaire, nombre de Perfadom 17]. Lecture OMéDIT.
// De 8 à 13 : à la perfusion, par extension du cas pratique OMéDIT (12 perfusions = 12 × Perfadom 17).
// À partir de 15 : Perfadom 19 complété, ou Perfadom 20 quand il coûte moins cher [CIR, moindre coût].
// À 20, la LPP se contredit : Perfadom 20 à partir de 21 perfusions (p. 71) ou au-delà de 14 (p. 56). Choix gardé le 31/12/2026.
const TABLE_GRAVITE = {
  1: [null, 1], 2: [null, 2], 3: [null, 3], 4: [null, 4], 5: [null, 5], 6: [null, 6],
  7: [18, 0],
  8: [null, 8], 9: [null, 9], 10: [null, 10], 11: [null, 11], 12: [null, 12], 13: [null, 13],
  14: [19, 0], 15: [19, 1], 16: [19, 2], 17: [19, 3], 18: [19, 4], 19: [19, 5],
  20: [20, 0], 21: [20, 0],
};

// Lecture Assurance maladie : pas plus de 6 Perfadom 17 sur 7 jours [AM p. 5, CIR p. 13 et 15], moins de 7 perfusions par semaine [LPP p. 56],
// cumul avec un Perfadom 18 permis la même semaine [LPP p. 57].
// De 8 à 13 : Perfadom 18 complété par des Perfadom 17. Combinaison déduite de ces règles et du moindre coût [CIR p. 7],
// sans exemple chiffré dans les textes ni confirmation de la CPAM.
// Appliquée même si le total reste sous 15 perfusions sur 28 jours (choix validé le 30/12/2026).
const TABLE_GRAVITE_AM = {
  ...TABLE_GRAVITE,
  8: [18, 1], 9: [18, 2], 10: [18, 3], 11: [18, 4], 12: [18, 5], 13: [18, 6],
};
const TABLES = { am: TABLE_GRAVITE_AM, omedit: TABLE_GRAVITE };

// lecture : "am" (Assurance maladie, le payeur) ou "omedit".
function combinaison(n, lecture = "am") {
  if (!Number.isInteger(n) || n < 0 || n > PERIODE * MAX_PERF_JOUR) throw new RangeError(`Nombre de perfusions impossible sur 7 jours : ${n}`);
  if (n === 0) return [];
  const [hebdo, p17] = TABLES[lecture][n];
  return [...(hebdo ? [{ id: hebdo, qty: 1 }] : []), ...(p17 ? [{ id: 17, qty: p17 }] : [])];
}

// Vrai si 15 Perfadom 17 ou plus tombent sur 28 jours continus. Simple alerte : le calcul ne change pas, car l'Assurance maladie
// admet le dépassement, sans aller au-delà de 6 sur 7 jours [AM p. 5]. Dans une semaine mixte, les Perfadom 17 sont placés sur les dernières perfusions.
function depasse28Jours(jours, periodes, lecture) {
  const p17 = Array(jours.length).fill(0);
  for (const p of periodes) {
    let reste = p.forfaits[lecture].find(f => f.id === 17)?.qty || 0;
    for (let j = Math.min(p.fin, jours.length - 1); j >= p.debut && reste; j--) { p17[j] = Math.min(jours[j], reste); reste -= p17[j]; }
  }
  return p17.some((_, j) => p17.slice(j, j + FENETRE_P17).reduce((a, b) => a + b, 0) >= LIMITE_P17);
}

// jours : nombre de perfusions pour chaque jour du calendrier, à partir du jour 0.
// Renvoie les périodes de 7 jours, recalées sur la date de reprise après une pause.
// forfaits et totaux sont donnés pour chaque lecture : { am, omedit }. divergence : vrai si les deux diffèrent.
// alerte28 : { am, omedit }, vrai si 15 Perfadom 17 ou plus tombent sur 28 jours.
function calculerCure({ jours, deplacement = false, cureRecente = false, autreMode = false }) {
  if (jours.some(n => !Number.isInteger(n) || n < 0 || n > MAX_PERF_JOUR)) throw new RangeError("De 0 à 3 perfusions par jour en gravité.");
  const actifs = jours.flatMap((n, i) => n ? [i] : []);
  const periodes = [], totaux = { am: {}, omedit: {} }, motifsSansP6 = [];
  if (!deplacement) motifsSansP6.push("vous ne vous déplacez pas au domicile");                         // [AM p. 8]
  if (cureRecente) motifsSansP6.push("la cure précédente s'est terminée il y a moins de 6 semaines");   // [CIR]
  if (autreMode) motifsSansP6.push("une pompe, un diffuseur ou une nutrition parentérale est en cours"); // [CIR]

  let debut = actifs[0], installer = !motifsSansP6.length;
  while (debut !== undefined) {
    const fin = debut + PERIODE - 1;
    const perfs = jours.slice(debut, fin + 1).reduce((a, b) => a + b, 0);
    const forfaits = {};
    for (const l of Object.keys(TABLES)) {
      forfaits[l] = [...(installer ? [{ id: 6, qty: 1 }] : []), ...combinaison(perfs, l)];
      forfaits[l].forEach(f => { totaux[l][f.id] = (totaux[l][f.id] || 0) + f.qty; });
    }
    periodes.push({ debut, fin, facturation: fin, perfs, forfaits, divergence: String(TABLE_GRAVITE_AM[perfs]) !== String(TABLE_GRAVITE[perfs]) });

    const suivante = actifs.find(j => j > fin);
    if (suivante === undefined) break;
    const ecart = suivante - actifs.filter(j => j <= fin).pop();
    debut = ecart >= PAUSE ? suivante : fin + 1;
    installer = ecart >= DELAI_NOUVELLE_CURE && deplacement && !autreMode;
  }
  const alerte28 = Object.fromEntries(Object.keys(TABLES).map(l => [l, depasse28Jours(jours, periodes, l)]));
  return { periodes, totaux, alerte28, divergence: periodes.some(p => p.divergence), motifsSansP6, premiere: actifs[0], derniere: actifs[actifs.length - 1] };
}

// Prescription → calendrier. joursSemaine : null (tous les jours) ou liste 0 (dimanche) à 6 (samedi).
function construireCalendrier({ duree, parJour, joursSemaine = null, premierJourSemaine = 1 }) {
  if (!Number.isInteger(duree) || duree < 1 || duree > 365) throw new RangeError("Indiquez une durée entre 1 et 365 jours.");
  return Array.from({ length: duree }, (_, i) => !joursSemaine || joursSemaine.includes((premierJourSemaine + i) % 7) ? parJour : 0);
}

// ─── Dates (AAAA-MM-JJ) ───
function ajouterJours(iso, n) {
  const [y, m, d] = iso.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, d + n)).toISOString().slice(0, 10);
}
function joursEntre(a, b) { return Math.round((Date.parse(b) - Date.parse(a)) / 86400000); }

// ─── Entretien intercure [AM p. 5, LPP II.3.3, p. 66] ───
// Voie non utilisée depuis 7 jours, 7 jours entre deux entretiens, 1 + 3 renouvellements sur 28 jours.
function evaluerEntretiens(derniereUtilisation, dates) {
  let dernier = null, nb = 0;
  return [...dates].sort().map(date => {
    const delta = joursEntre(derniereUtilisation, date);
    if (delta < 7) return { date, statut: "non", motif: delta < 0 ? "Date antérieure à la dernière utilisation de la voie." : `La voie a été utilisée ${delta === 0 ? "le jour même" : `${delta} jour${delta > 1 ? "s" : ""} plus tôt`}. Il faut au moins 7 jours.` };
    if (dernier && joursEntre(dernier, date) < 7) return { date, statut: "non", motif: "Moins de 7 jours après l'entretien précédent." };
    if (delta > 28) { dernier = date; return { date, statut: "verifier", motif: "Plus de 28 jours après la dernière utilisation : les textes ne précisent pas la règle. Demandez à la CPAM." }; }
    if (nb >= 4) return { date, statut: "non", motif: "Déjà 4 entretiens sur 28 jours." };
    nb++; dernier = date;
    return { date, statut: "oui", motif: `Entretien ${nb} sur 4 possibles en 28 jours.` };
  });
}

if (typeof module !== "undefined") module.exports = { FORFAITS, TABLE_GRAVITE, TABLE_GRAVITE_AM, combinaison, calculerCure, construireCalendrier, evaluerEntretiens, ajouterJours };
