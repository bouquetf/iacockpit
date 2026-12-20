# Plan d’implémentation des stories

## Périmètre et décisions appliquées

- Les 29 stories couvrent le lot 1 (MVP), tous les lots 2 à 8 et les extensions explicitement demandées : import de l’export Markdown du Space, portefeuille d’accès et modèles distants.
- Le produit reste mono-utilisateur local. Les droits par projet, source, contexte et opération restent obligatoires pour les connecteurs et agents ; aucune conception multiutilisateur n’est demandée.
- Les garanties de passerelle, audit, révision, idempotence, confirmation réelle, reprise des effets incertains et sauvegarde/restauration sont intégrées aux parcours concernés, pas reportées à une phase commune tardive.
- L’import du Space est une extension après les fondations du lot 4 : import explicite de fichiers Markdown, aperçu et rapprochement, sans synchronisation continue ni format supposé.
- Le portefeuille est un prérequis aux intégrations authentifiées. Les modèles distants viennent après l’inférence locale et nécessitent une autorisation explicite de sortie ; aucun repli réseau implicite.

## Ordre d’implémentation recommandé

1. **Story #001 — Projets et actions** (priorité haute, lot 1). Socle métier stable pour toutes les autres stories.
2. **Story #002 — Revue du jour** (priorité haute, lot 1). Rend les projets et échéances immédiatement utilisables.
3. **Stories #003, #004 et #006 — Résultats/attentes, reports et reprise de contexte** (lot 1, parallélisables après #001–#002). Elles couvrent les principaux gestes quotidiens et préservent les décisions confirmées.
4. **Story #005 — Regroupement d’actions** (lot 1). S’appuie sur l’identité des actions et la sémantique de report.
5. **Story #007 — Persistance, sauvegarde et restauration** (lot 1). Valider le redémarrage et la reprise avant d’accumuler les services durables des lots suivants.
6. **Stories #008 et #026 — Délégation locale et portefeuille d’accès** (lot 2 et fondation transverse, parallélisables après #007). #008 établit file, worker et inférence locale ; #026 protège les identifiants avant les connecteurs authentifiés.
7. **Stories #009, #010, #013 et #015 — Voix, sources locales, simulation et workflow logiciel** (lots 3, 4, 5 et 7 ; à lancer après le lot 2, en parallèle selon les capacités). Les lots 3, 5 et 7 peuvent avancer indépendamment après le lot 2 ; #010 réutilise le modèle local pour les embeddings.
8. **Stories #011 puis #012 — Connaissances versionnées puis wiki** (lot 4). La provenance et les droits des sources précèdent les projections Markdown.
9. **Stories #014 et #028 — Événements externes et calendrier local** (lot 6). Construire le calendrier/rappels partagés avant d’y rattacher un connecteur et ses règles de reprise ; #014 dépend aussi du portefeuille.
10. **Story #016, puis #017 et #018 — Worktrees, livraison et option ACP** (lot 7). Les worktrees dépendent du suivi de workflow ; publication de binaire et ACP peuvent ensuite progresser en parallèle.
11. **Stories #019, #021, #022 et #027 — NAS, façade MCP, second harnais et modèle distant** (lot 8 et extension distante, parallélisables après leurs fondations respectives). #020 suit l’intégration NAS ; #023 suit la façade pour la revue A2A.
12. **Stories #020, #023 et #024 — Drive, revue A2A et recherche Web** (lot 8). Elles réutilisent le contrôle de sources et d’outils ; A2A reste distinct du worker local et d’ACP.
13. **Story #029 — Reprise guidée d’un projet** (extension après le lot 2), puis **Story #025 — Import de l’export Markdown du Space** (extension après les lots 4). Pour #025, obtenir un échantillon réel avant de définir l’extraction.

## Stories développables en parallèle

- **Après #001–#002** : #003, #004 et #006 ; #005 rejoint le groupe lorsque #004 est livré.
- **Après le lot 2 et #007** : #009, #010, #013, #015 et #026 peuvent avancer selon la capacité des équipes ; respecter les dépendances propres à #009 et #010.
- **Lot 4** : #011 après #010, puis #012 après #011 ; leur génération ne bloque pas la simulation #013 ni les worktrees #016.
- **Lot 7** : #016 après #015 ; #017 et #018 sont parallélisables après #016.
- **Lot 8** : #019, #021 et #027 peuvent démarrer en parallèle lorsque leurs dépendances sont prêtes ; #022 suit #016. Ensuite #020 suit #019, #023 suit #021, et #024 suit #010/#011/#021.
- **Extensions** : #029 peut suivre les fondations #001/#006/#008 ; #025 attend #007/#010/#011 et la fourniture d’un export Markdown d’essai.

## Couverture des cas d’utilisation

| Cas | Stories principales |
| --- | --- |
| UC-01 Consulter les échéances ouvertes | #002 |
| UC-02 Passer les échéances en revue | #002, #006 |
| UC-03 Consigner un résultat | #003 |
| UC-04 Reporter ou réordonner | #004, #013 |
| UC-05 Regrouper des actions | #005 |
| UC-06 Gérer un projet | #001 |
| UC-07 Consigner ou retrouver une connaissance | #010, #011, #025 |
| UC-08 Faire un bilan et préparer la suite | #003, #011 |
| UC-09 Gérer le calendrier | #028 |
| UC-10 Gérer les rappels et récurrences | #028, #014 |
| UC-11 Reprendre un projet ou choisir une action | #006, #029 |
| UC-12 Consolider une discussion à la demande | #011, #025 |
| UC-13 Recevoir et retrouver une notification | #008, #014, #028 |

## Diagramme de dépendances

```mermaid
flowchart TD
    S001["#001 Projets et actions"] --> S002["#002 Revue du jour"]
    S001 --> S003["#003 Résultats et attentes"]
    S002 --> S003
    S001 --> S004["#004 Reports et ordre"]
    S002 --> S004
    S001 --> S005["#005 Regroupements"]
    S004 --> S005
    S001 --> S006["#006 Contexte et reprise"]
    S002 --> S006
    S001 --> S007["#007 Persistance et restauration"]
    S002 --> S007
    S003 --> S007
    S004 --> S007
    S005 --> S007
    S006 --> S007
    S006 --> S008["#008 Délégation locale"]
    S007 --> S008
    S007 --> S026["#026 Portefeuille de secrets"]
    S002 --> S009["#009 Voix"]
    S003 --> S009
    S004 --> S009
    S008 --> S009
    S001 --> S010["#010 Sources locales"]
    S007 --> S010
    S008 --> S010
    S001 --> S011["#011 Connaissances"]
    S010 --> S011
    S010 --> S012["#012 Wiki"]
    S011 --> S012
    S004 --> S013["#013 Simulation"]
    S006 --> S013
    S003 --> S014["#014 Connecteur événementiel"]
    S006 --> S014
    S008 --> S014
    S026 --> S014
    S028["#028 Calendrier et rappels"] --> S014
    S007 --> S015["#015 Workflow logiciel"]
    S008 --> S015
    S015 --> S016["#016 Worktrees Git"]
    S007 --> S016
    S015 --> S017["#017 Build et binaire"]
    S016 --> S017
    S007 --> S017
    S015 --> S018["#018 ACP optionnel"]
    S016 --> S018
    S010 --> S019["#019 NAS"]
    S026 --> S019
    S010 --> S020["#020 Google Drive"]
    S019 --> S020
    S026 --> S020
    S015 --> S021["#021 Façade MCP"]
    S026 --> S021
    S015 --> S022["#022 Second harnais"]
    S016 --> S022
    S026 --> S022
    S015 --> S023["#023 Revue A2A"]
    S007 --> S023
    S021 --> S023
    S026 --> S023
    S010 --> S024["#024 Recherche Web"]
    S011 --> S024
    S021 --> S024
    S026 --> S024
    S007 --> S025["#025 Import Space Markdown"]
    S010 --> S025
    S011 --> S025
    S008 --> S027["#027 Modèle distant"]
    S026 --> S027
    S001 --> S028
    S002 --> S028
    S004 --> S028
    S007 --> S028
    S001 --> S029["#029 Reprise guidée"]
    S006 --> S029
    S008 --> S029
```

## Notes

- Les dépendances du diagramme indiquent des prérequis de valeur ou de sûreté, pas une obligation de livrer chaque capacité de lot 8 avant la suivante.
- Les stories #018, #024, #025 et #027 restent respectivement une option à valider, une extension activable, un import ultérieur et une capacité distante future ; elles ne sont pas des prérequis du MVP.
- Les stories de connecteur doivent chacune tester droits, révocation, échecs et reprise sur la source concernée avant activation.