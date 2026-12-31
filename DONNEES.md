# Données et documents d'autres organismes

La licence du fichier [LICENSE](LICENSE) couvre le code et les textes propres à Mémo Comptoir. **Elle ne couvre pas les éléments ci-dessous**, qui restent soumis aux conditions de leurs auteurs.

**Chaque repreneur doit demander sa propre autorisation** à l'organisme concerné, en précisant si son usage est commercial, ou retirer les données. Cela vaut pour toutes les lignes marquées « Autorisation propre à chaque repreneur ».

| Source | Où, dans ce dépôt | Conditions |
|---|---|---|
| RESPADD et Pr Marc Ansseau, [« Les benzodiazépines et leurs étoiles »](https://www.respadd.org/publications/les-benzodiazepines-et-leurs-etoiles/) | `donnees-benzodiazepines.js`, `code-source/benzodiazepines/notes-etoiles.csv` | Accord préalable écrit obligatoire pour un usage public ou commercial ([mentions légales](https://www.respadd.org/mentions-legales/)). **Autorisation propre à chaque repreneur.** |
| OMéDIT Normandie et Société française de pharmacie clinique, [liste des médicaments écrasables](https://www.omedit-normandie.fr/boite-a-outils/bon-usage/liste-des-medicaments-ecrasables/liste-des-medicaments-ecrasables,3184,3511.html) | `donnees-ecrasables.js` | Accord préalable et écrit de l'éditeur ([mentions légales](https://www.omedit-normandie.fr/mentions-legales/mentions-legales,1239,815.html)). Utilisée ici sans but commercial. **Autorisation propre à chaque repreneur.** |
| Hôpitaux universitaires de Genève, tableaux de conservation ([exemple](https://www.hug.ch/pharmacie/recommandations/document/frigo_contenu)) | `donnees-conservation.js` | Aucun droit de réutilisation trouvé sur ces pages. **Autorisation propre à chaque repreneur.** |
| Hôpitaux universitaires de Genève, [carte des cytochromes](https://www.hug.ch/sites/interhug/files/structures/pharmacologie_et_toxicologie_cliniques/images/carte_des_cytochromes_2020.pdf), mars 2020 | `donnees-cytochromes.js`, `code-source/cytochromes/extraction-2020.json` | Document sous copyright. **Autorisation propre à chaque repreneur.** |
| [Base de données publique des médicaments](https://base-donnees-publique.medicaments.gouv.fr/telechargement) | `donnees-benzodiazepines.js`, `donnees-cytochromes.js`, `donnees-conservation.js`, `donnees-ecrasables.js`, `donnees-rcp.js`, `code-source/benzodiazepines/cache/` | Réutilisation libre et gratuite : citer la source, son adresse et la date de mise à jour, ne pas suggérer de caution officielle. |
| Agence européenne des médicaments, [RCP européens](https://www.ema.europa.eu/en/medicines) | `donnees-rcp.js`, `code-source/memo-comptoir/conservation-rcp/ema-rcp.json` | Reproduction et diffusion autorisées, usage commercial compris, à condition de citer l'EMA comme source, sauf contenus appartenant à des tiers ([mention légale](https://www.ema.europa.eu/en/about-us/about-website/legal-notice)). |
| HAS, ANSM, OMéDIT Grand Est, NICE | repères et courts extraits cités dans l'outil Benzodiazépines ; liens sur la page [Sources](https://memocomptoir.app/sources.html) | Documents non reproduits ici. Conditions de réutilisation non vérifiées. |
| Assurance maladie, LPP, OMéDIT Île-de-France et Hauts-de-France | règles et courts extraits cités dans l'outil Perfadom ; liens sur la page [Sources](https://memocomptoir.app/sources.html) | Documents non reproduits ici. Conditions de réutilisation non vérifiées. |

Les mêmes données se trouvent à la racine du dépôt et dans `code-source/`.
