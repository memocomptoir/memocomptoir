# Mémo Comptoir

Outils web gratuits pour les pharmaciens, les préparateurs en officine et les étudiants : <https://memocomptoir.app>

Ce dépôt contient le site publié (à la racine) et de quoi le refaire (dossier `code-source/`). Vous pouvez reprendre le projet : ce document explique comment.

## Ce que vous pouvez réutiliser

- **Le code et les textes propres au site** : licence MIT, voir [LICENSE](LICENSE).
- **Les données tirées d'autres organismes** : elles ne sont pas couvertes par cette licence. Certaines exigent une autorisation que vous devrez demander vous-même. Lisez [DONNEES.md](DONNEES.md) avant toute republication.
- **La police** Atkinson Hyperlegible : [licence SIL Open Font 1.1](polices/LICENCE-OFL.txt).

Si vous publiez votre version, donnez-lui un autre nom et une autre adresse de contact, pour que les utilisateurs sachent à qui s'adresser. C'est une demande, pas une condition de la licence.

Le projet est conçu par un docteur en pharmacie. Le code a été écrit principalement par Claude, l'IA d'Anthropic, à sa demande.

## Avertissement

Outils d'aide, non exhaustifs, fournis sans garantie. Ils ne remplacent pas le jugement du professionnel de santé. Si vous republiez une version, il vous revient de vérifier les données et vos obligations légales. Pour le calcul de réduction de l'outil Benzodiazépines, vérifiez en particulier la réglementation des dispositifs médicaux.

## Organisation

| Emplacement | Contenu |
|---|---|
| racine du dépôt | le site tel qu'il est en ligne : HTML, CSS et JavaScript, sans serveur ni base de données |
| `CNAME` | le nom de domaine, lu par GitHub Pages : à remplacer par le vôtre |
| `code-source/memo-comptoir/generer.py` | fabrique toutes les pages ; les textes du site s'y modifient |
| `code-source/memo-comptoir/sources_outils.py` | détail des sources affiché sur la page Sources |
| `code-source/memo-comptoir/icones/` | icônes des raccourcis sur téléphone |
| `code-source/memo-comptoir/site/` | style commun, icône et police, à modifier à la main |
| `code-source/memo-comptoir/perfadom/` | outil Perfadom : moteur de calcul, page et tests |
| `code-source/benzodiazepines/` | outil Benzodiazépines : notes, page, calcul de réduction et script de fabrication des données |

Les outils encore en construction n'ont pas leur code ici.

## Refaire le site

Il faut Python 3.12 ou plus récent. Aucune bibliothèque à installer.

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

**Perfadom.** Les règles sont dans `perfadom/moteur-perfadom.js`, avec leur source en commentaire. La page `perfadom-officine.html` contient une copie du moteur : modifier les deux, `generer.py` s'arrête s'ils diffèrent. Vérifier ensuite avec Node.js :

```
cd code-source/memo-comptoir/perfadom
node --test moteur-perfadom.test.js
```

À reprendre : comparer les règles au texte de la LPP en vigueur (l'extrait utilisé date de mai 2019), et faire confirmer par l'Assurance maladie la combinaison Perfadom 18 + Perfadom 17.

**Benzodiazépines.** Les notes sont dans `notes-etoiles.csv`. Le calcul de réduction est dans `benzodiazepines-calcul.js` ; ses choix sans source directe sont signalés sur la page Sources. Pour refaire les données :

1. Lancer `generer.py` sans option : le script suivant a besoin du site complet dans `site/`. Tant que l'outil Conservation n'est pas dans ce dépôt, lancer plutôt `generer.py --ligne`, puis copier `publication/index.html` dans `site/`.
2. Télécharger `CIS_bdpm.txt` et `CIS_COMPO_bdpm.txt` depuis la [base de données publique des médicaments](https://base-donnees-publique.medicaments.gouv.fr/telechargement) et les placer dans `code-source/memo-comptoir/conservation/sources/`.
3. Changer la date `MAJ` dans `construire.py`, puis lancer `python3 construire.py --fiches`, qui relit les RCP.

**Dates affichées.** Elles se changent à la main dans `DATES`, au début de `generer.py`. Ne les changer qu'après avoir vraiment relu les sources.

## Contact

<contact@memocomptoir.fr>, sans aucune donnée de patient.
