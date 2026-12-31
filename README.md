# Mémo Comptoir

Outils web gratuits pour les professionnels de santé (pharmaciens, préparateurs en officine, médecins, infirmiers) et les étudiants : <https://memocomptoir.app>

Ce dépôt contient le site publié (à la racine) et de quoi le refaire (dossier `code-source/`). Vous pouvez reprendre le projet : ce document explique comment.

## Ce que vous pouvez réutiliser

- **Le code et les textes propres au site** : licence MIT, voir [LICENSE](LICENSE).
- **Les données tirées d'autres organismes** : elles ne sont pas couvertes par cette licence. Chaque repreneur doit demander sa propre autorisation quand elle est nécessaire. Lisez [DONNEES.md](DONNEES.md) avant toute republication.
- **La police** Atkinson Hyperlegible : [licence SIL Open Font 1.1](polices/LICENCE-OFL.txt).

Si vous publiez votre version, donnez-lui un autre nom et une autre adresse de contact, pour que les utilisateurs sachent à qui s'adresser. C'est une demande, pas une condition de la licence.

Le projet est conçu par un docteur en pharmacie. Le code a été écrit principalement par Claude, l'IA d'Anthropic, à sa demande.

## Avertissement

Outils d'aide, non exhaustifs, fournis sans garantie. Ils ne remplacent pas le jugement du professionnel de santé. Si vous republiez une version, il vous revient de vérifier les données et vos obligations légales. Si vous ajoutez un calcul de dose ou une détection d'interactions, vérifiez en particulier la réglementation des dispositifs médicaux.

## Organisation

| Emplacement | Contenu |
|---|---|
| racine du dépôt | le site tel qu'il est en ligne : HTML, CSS et JavaScript, sans serveur ni base de données |
| `CNAME` | le nom de domaine, lu par GitHub Pages : à remplacer par le vôtre |
| `code-source/memo-comptoir/generer.py` | fabrique toutes les pages ; les textes du site s'y modifient |
| `code-source/memo-comptoir/sources_outils.py` | détail des sources affiché sur la page Sources |
| `code-source/memo-comptoir/icones/` | icônes des raccourcis sur téléphone |
| `code-source/memo-comptoir/site/` | style commun, icône et police, à modifier à la main |
| `code-source/memo-comptoir/entree/` | fenêtre d'entrée réservant le site aux professionnels de santé et aux étudiants |
| `code-source/memo-comptoir/sombre/` | version sombre du site |
| `code-source/memo-comptoir/perfadom/` | outil Perfadom : moteur de calcul, page et tests |
| `code-source/benzodiazepines/` | outil Benzodiazépines : notes, page et script de fabrication des données |
| `code-source/cytochromes/` | outil Cytochromes : lecture de la carte, page et script de fabrication des données |
| `code-source/memo-comptoir/conservation-rcp/` | outil Conservation : page (`r/`), données (`out/`) et scripts de lecture des tableaux et des RCP |
| `code-source/ecrasables/` | outil Écrasables : page et script de fabrication des données |
| `code-source/plan-de-prise/sources/commun.py` | règles qui relient la liste des écrasables aux produits du commerce |

L'outil Plan de prise, encore en construction, n'a pas sa page ici.

## Refaire le site

Il faut Python 3.12 ou plus récent. Aucune bibliothèque à installer pour refaire le site.

```
cd code-source/memo-comptoir
python3 generer.py --ligne
```

Le résultat est dans `code-source/memo-comptoir/publication/`. Pour le voir :

```
python3 -m http.server --directory publication
```

puis ouvrir <http://localhost:8000>. Pour publier, copier le contenu de `publication/` à la racine du dépôt, sans supprimer `CNAME`. GitHub Pages met le site à jour après l'envoi.

## Mettre à jour un outil

Règles suivies jusqu'ici, à conserver : ne jamais inventer une donnée, afficher « non renseigné » quand la source ne dit rien, citer la source et sa date, ne rien enregistrer sur les patients.

**Préparation commune à tous les outils sauf Perfadom :**

1. Lancer `python3 generer.py` sans option : les scripts des outils ont besoin du site complet dans `site/`.
2. Télécharger `CIS_bdpm.txt`, `CIS_COMPO_bdpm.txt` et `CIS_CIP_bdpm.txt` depuis la [base de données publique des médicaments](https://base-donnees-publique.medicaments.gouv.fr/telechargement) et les placer dans `code-source/memo-comptoir/conservation-rcp/sources/`.
3. Installer les bibliothèques Python `pdfplumber` et `openpyxl`, et la commande `pdftotext` (Poppler).

Après chaque mise à jour, relancer `generer.py --ligne`.

**Perfadom.** Les règles sont dans `perfadom/moteur-perfadom.js`, avec leur source en commentaire. La page `perfadom-officine.html` contient une copie du moteur : modifier les deux, `generer.py` s'arrête s'ils diffèrent. Vérifier ensuite avec Node.js :

```
cd code-source/memo-comptoir/perfadom
node --test moteur-perfadom.test.js
```

À reprendre : comparer les règles au texte de la LPP publié sur Légifrance (la version utilisée est celle reproduite par la HAS en mai 2025). La combinaison Perfadom 18 + Perfadom 17 est déduite des textes, sans confirmation de l'Assurance maladie.

**Benzodiazépines.** Les notes sont dans `notes-etoiles.csv`. Changer la date `MAJ` dans `construire.py`, puis lancer `python3 construire.py --fiches`, qui relit les RCP.

**Cytochromes.** `extraction-2020.json` contient la lecture de la carte, `donnees-cytochromes.js` les données publiées.

1. Si la carte change : télécharger le PDF, lancer `python3 extraire.py carte.pdf extraction-2020.json`, puis `python3 verifier-page-entiere.py carte.pdf extraction-2020.json`. L'écart attendu avec la page entière est la légende (une ou deux cases par couleur). L'extraction dépend de la mise en page de la carte de 2020 : une autre version demandera de l'adapter.
2. Changer les dates `BDPM` et `CONTROLE` dans `construire.py`, puis le lancer. Relire les nouvelles correspondances de noms.

**Conservation.** Tout se passe dans `conservation-rcp/`.

1. Tableaux des HUG : télécharger les quatre documents ([frigo_contenu](https://www.hug.ch/pharmacie/recommandations/document/frigo_contenu), [conservation_liquides_oraux](https://www.hug.ch/pharmacie/recommandations/document/conservation_liquides_oraux), [conservation_formes_topiques](https://www.hug.ch/pharmacie/recommandations/document/conservation_formes_topiques), [poudres_apres_ouverture](https://www.hug.ch/pharmacie/recommandations/document/poudres_apres_ouverture)) dans `sources/`, sous ces noms et sans extension. Changer les dates en tête de `construire.py`, puis le lancer.
2. RCP : lancer `recolte_rcp.py` (environ 5 000 fiches, 10 minutes), `recolte_ema.py --verifier` (ne relit que les PDF européens modifiés), `extraire_ema.py`, puis `extraire_rcp.py`.
3. Relire les différences avant de publier. Un délai ne doit jamais passer d'une marque ou d'une présentation à une autre.

**Écrasables.** Télécharger la [liste de l'OMéDIT Normandie](https://www.omedit-normandie.fr/boite-a-outils/bon-usage/liste-des-medicaments-ecrasables/liste-des-medicaments-ecrasables,3184,3511.html) (fichier Excel) sous le nom `code-source/ecrasables/sources/omedit.xlsx`, changer les dates en tête de `construire.py`, puis le lancer. Se fier au contenu du fichier, pas à la date de son nom.

**Dates affichées.** Elles se changent à la main dans `DATES`, au début de `generer.py`. Ne les changer qu'après avoir vraiment relu les sources.

## Contact

<contact@memocomptoir.fr>, sans aucune donnée de patient.
