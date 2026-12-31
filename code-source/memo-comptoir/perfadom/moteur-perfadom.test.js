// Lancer : node --test moteur-perfadom.test.js
const test = require("node:test"), assert = require("node:assert/strict");
const m = require("./moteur-perfadom.js");
const cure = (duree, parJour, o = {}) => m.calculerCure({ jours: m.construireCalendrier({ duree, parJour }), deplacement: true, ...o });
const memes = (r, attendu) => { assert.deepEqual(r.totaux, { am: attendu, omedit: attendu }); assert.equal(r.divergence, false); };
const z = n => Array(n).fill(0), u = (n, k = 1) => Array(n).fill(k);

test("13 jours à 2 par jour : cas pratique OMéDIT IDF et lecture Assurance maladie", () => {
  const r = cure(13, 2);
  assert.deepEqual(r.totaux, { am: { 6: 1, 19: 1, 18: 1, 17: 5 }, omedit: { 6: 1, 19: 1, 17: 12 } });
  assert.deepEqual(r.periodes.map(p => p.divergence), [false, true]);
  assert.equal(r.divergence, true);
});
test("4 jours à 2 par jour : deux lectures, même sous 15 perfusions sur 28 jours", () =>
  assert.deepEqual(cure(4, 2).totaux, { am: { 6: 1, 18: 1, 17: 1 }, omedit: { 6: 1, 17: 8 } }));
test("7, 10 et 14 jours à 1 par jour", () => {
  memes(cure(7, 1), { 6: 1, 18: 1 });
  memes(cure(10, 1), { 6: 1, 18: 1, 17: 3 });
  memes(cure(14, 1), { 6: 1, 18: 2 });
});
test("10 et 12 jours à 3 par jour", () => {
  assert.deepEqual(cure(10, 3).totaux, { am: { 6: 1, 20: 1, 18: 1, 17: 2 }, omedit: { 6: 1, 20: 1, 17: 9 } });
  memes(cure(12, 3), { 6: 1, 20: 1, 19: 1, 17: 1 });
});
test("tables : forfait hebdomadaire à 7 et 14, sinon la combinaison la moins coûteuse", () => {
  // Tarifs de contrôle OMéDIT IDF 28/10/2024, utilisés uniquement ici.
  const prix = { 17: 10.80, 18: 76.02, 19: 143.80, 20: 204.24 }, cap = { 18: 7, 19: 14, 20: 21 };
  for (let n = 1; n <= 21; n++) {
    if (n === 7 || n === 14) continue;
    const c = [null, 18, 19, 20].flatMap(h => { const k = Math.max(0, n - (h ? cap[h] : 0)); return h === 20 && k ? [] : [{ v: [h, k], p: (h ? prix[h] : 0) + k * prix[17] }]; });
    c.sort((a, b) => a.p - b.p);
    assert.deepEqual(m.TABLE_GRAVITE[n], c[0].v, `OMéDIT, n = ${n}`);
    assert.deepEqual(m.TABLE_GRAVITE_AM[n], c.find(x => x.v[1] <= 6).v, `Assurance maladie, n = ${n}`);
  }
});
test("le nombre de perfusions est toujours couvert, jamais 17 avec 20", () => {
  const cap = { 17: 1, 18: 7, 19: 14, 20: 21 };
  for (const l of ["am", "omedit"]) for (let n = 1; n <= 21; n++) {
    const c = m.combinaison(n, l);
    assert.ok(c.reduce((s, f) => s + cap[f.id] * f.qty, 0) >= n);
    assert.ok(!(c.some(f => f.id === 17) && c.some(f => f.id === 20)));
  }
});
test("les lectures divergent de 8 à 13 perfusions sur 7 jours, et seulement là", () => {
  for (let n = 1; n <= 21; n++) {
    const jours = Array.from({ length: 7 }, (_, i) => Math.min(3, Math.max(0, n - 3 * i)));
    assert.equal(m.calculerCure({ jours }).divergence, n >= 8 && n <= 13, `n = ${n}`);
  }
});
test("Assurance maladie : jamais plus de 6 Perfadom 17 sur 7 jours", () => {
  for (let n = 1; n <= 21; n++) assert.ok(m.combinaison(n).every(f => f.id !== 17 || f.qty <= 6), `n = ${n}`);
});
test("facturation à J+6, J+13", () => assert.deepEqual(cure(10, 1).periodes.map(p => p.facturation), [6, 13]));
test("pause de 7 jours ou plus : la période repart du jour de reprise", () => {
  const r = m.calculerCure({ jours: [...u(3), ...z(7), ...u(5)], deplacement: true });
  assert.deepEqual(r.periodes.map(p => [p.debut, p.facturation, p.perfs]), [[0, 6, 3], [10, 16, 5]]);
  memes(r, { 6: 1, 17: 8 });
});
test("pause plus courte : la grille ne bouge pas", () => {
  const r = m.calculerCure({ jours: [...u(6), ...z(5), ...u(4)], deplacement: true });
  assert.deepEqual(r.periodes.map(p => p.debut), [0, 7, 14]);
});
test("nouveau Perfadom 6 seulement après 6 semaines", () => {
  const a = ecart => m.calculerCure({ jours: [1, ...z(ecart - 1), 1], deplacement: true }).totaux.am[6];
  assert.equal(a(41), 1); assert.equal(a(42), 2);
});
test("pas de Perfadom 6 au comptoir, après cure récente ou avec un autre mode", () => {
  for (const o of [{ deplacement: false }, { cureRecente: true }, { autreMode: true }]) assert.equal(cure(7, 1, o).totaux.am[6], undefined);
});
test("cure récente : un nouveau Perfadom 6 redevient possible 6 semaines plus tard", () =>
  assert.equal(m.calculerCure({ jours: [1, ...z(41), 1], deplacement: true, cureRecente: true }).totaux.am[6], 1));
test("lundi, mercredi, vendredi pendant 14 jours", () => {
  const jours = m.construireCalendrier({ duree: 14, parJour: 1, joursSemaine: [1, 3, 5], premierJourSemaine: 1 });
  memes(m.calculerCure({ jours, deplacement: true }), { 6: 1, 17: 6 });
});
test("toutes les perfusions sont comptées une seule fois (2 000 calendriers)", () => {
  let g = 7; const r = () => (g = (g * 48271) % 2147483647) / 2147483647;
  for (let k = 0; k < 2000; k++) {
    const jours = Array.from({ length: 1 + Math.floor(r() * 90) }, () => r() < .5 ? 0 : 1 + Math.floor(r() * 3));
    const c = m.calculerCure({ jours });
    assert.equal(c.periodes.reduce((s, p) => s + p.perfs, 0), jours.reduce((a, b) => a + b, 0));
    c.periodes.forEach((p, i) => { assert.ok(p.perfs > 0); if (i) assert.ok(p.debut > c.periodes[i - 1].fin); });
  }
});
test("alerte à partir de 15 Perfadom 17 sur 28 jours, sans changer le calcul", () => {
  const sem = (joursSemaine, duree = 28) => m.calculerCure({ jours: m.construireCalendrier({ duree, parJour: 1, joursSemaine }) });
  const non = { am: false, omedit: false }, oui = { am: true, omedit: true };
  assert.deepEqual(sem([1, 3, 5], 84).alerte28, non);
  assert.deepEqual(sem([1, 2, 4, 5]).alerte28, oui);
  assert.deepEqual(sem([1, 2, 4, 5]).totaux.am, { 17: 16 });
  assert.deepEqual(cure(28, 1).alerte28, non);
  assert.deepEqual(m.calculerCure({ jours: [...u(4, 2), ...z(3), ...u(4, 2)] }).alerte28, { am: false, omedit: true });
  const a = ecart => m.calculerCure({ jours: [...u(5), ...z(2), ...u(5), ...z(2), ...u(4), ...z(ecart), 1] }).alerte28.am;
  assert.equal(a(9), true); assert.equal(a(10), false); // 15e perfusion au 28e jour, puis au 29e
});
test("calendrier vide et saisies impossibles", () => {
  assert.deepEqual(m.calculerCure({ jours: [0, 0] }).periodes, []);
  assert.throws(() => m.calculerCure({ jours: [4] })); assert.throws(() => m.construireCalendrier({ duree: 0, parJour: 1 }));
});
test("entretien : 7 jours d'écart, 4 sur 28 jours, puis à vérifier", () =>
  assert.deepEqual(m.evaluerEntretiens("2026-11-01", ["2026-11-05", "2026-11-08", "2026-11-12", "2026-11-15", "2026-11-22", "2026-11-29", "2026-12-06"]).map(r => r.statut),
    ["non", "oui", "non", "oui", "oui", "oui", "verifier"]));
