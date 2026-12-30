# Reçu de la tâche 001

30 décembre 2026, story/073 à 89fad759fe369b34ad3121edf3e6ff9b9779124c. [Plan](plan.json), [missions](missions.json), [reproduction avant modification](avant.md), [matrice](non-fonctionnel.md). Contextes vierges distincts, profils TOML transmis par chemin. Modèles et coût non communiqués. Heures locales arrondies. Les chemins produit des deux auteurs correspondent à leurs listes dans missions.json. Aucune écriture produit par les relecteurs. Aucun changement dans les espaces voisins.

## Déroulement

- 01 h 49 à 01 h 58, a1. Contrat v1, contrôle du contexte et de la pièce hôte, rejeu déterministe, décision, export, tests et guide CI. À 01 h 52 extension limitée à la fixture positive de tools/test_inspection_equivalence.py après contrôle du mandat. Python 3.13.7, JDK 25.0.5.1 disponible. 8 tests du contrat, 1 de saturation et 12 du lecteur réussis. Vérification du lancement direct par python -I -B tools/deploy_local.py --help.
- 01 h 58 à 02 h 00, i1 et r1 en parallèle. Compilation en mémoire des dix fichiers Python et cinq tests sur doubles réussis. Relecture défavorable. Le regroupement global pouvait accepter deux témoins successifs incomplets. Le lecteur ne comparait pas le SHA demandé du manifeste à celui du rapport. Liste d’archivage incomplète. Seuils et rejeu déjà partagés.
- 02 h 00 à 02 h 03, a2. Reproduction des deux écarts et unique reprise. Contrôle par paire et rapprochement du SHA, tests négatifs et positifs, mise à jour des deux guides et commande de recalcul local. Neuf tests du contrat et treize du lecteur réussis. Exemple du guide rejoué en mémoire sur flux valide, incomplet et doublon. Le parent a contrôlé puis retiré uniquement les sorties temporaires synthétiques des essais échoués (11 dossiers vides, puis 6 jeux factices). Le répertoire build/073 conserve la demande privée de validation.

## Commandes et résultats

À la racine, code 0 après reprise lorsque nécessaire. Ne pas additionner les relances. Dernière mesure applicable par suite, 28 tests distincts. Durées individuelles non relevées.

| Commande ou méthode | Résultat |
| --- | --- |
| `python -B -m unittest ci.test_observations` | 9 réussis sur a2 |
| `python -B -m unittest ci.test_broker.QualificationTests.test_concurrency_sampling_stops_on_resource_saturation` | 1 réussi sur a1, fonction de saturation inchangée depuis |
| `python -B -m unittest ci.test_build.QualificationStartTests ci.test_build.QualificationSamplingTests` | 3 + 2 réussis sur doubles, sonde inchangée depuis i1 |
| `python -I -B -` avec `unittest.TestLoader().discover("tools", pattern="test_deploy_local.py")` et `tempfile.tempdir` sous build/073 | 13 réussis sur a2. Les essais initiaux dans le bac ont échoué sur les permissions Windows des répertoires temporaires, puis exécution locale autorisée hors bac avec doubles de services. |
| Compilation Python en mémoire par compile et contrôle des liens locaux, `git diff --check` | Réussis. Aucun générateur ni cache de résultat. |

## Rapprochement des critères

| Obligations | Attendu et observation | Preuve |
| --- | --- | --- |
| C2, C3, C10 | Deux branches, une paire de tentatives couvrant les trois rôles, plafonds 1 et 2. Intervalles contigus acceptés, chevauchements excessifs et lectures croisées refusés. | Tests half_open, successive_witnesses et measured_failures de ci/test_observations.py |
| C6, C7, S4 | Candidat, paquet et installation liés. Dossier absent ou partiel bloqué. Incident mesuré refusé. | Tests decision, substitutions, shifted_collection, host_binding, terminal_window et tests export dans tools/test_deploy_local.py |
| C8, C11, S2, S6, R4 | Aucun service créé, diagnostic sans marqueur privé, relecture locale de l’export et reprise documentée. Résidus et fuites restent soumis aux contrôles de #027. | Tests sur doubles, état de build/073 et ci/README.md. Pas de preuve de nettoyage d’une installation réelle. |
| Q1, Q6, Q9 | Compilation sans erreur, régression automatisée et relecture sur le contrat et les consommateurs. | Commandes ci-dessus, relecture et audit |
| W1 à W5, W7 à W9 | Seuils préservés, cadrage et exclusions motivées, contrôles isolés applicables, réemploi des tests inchangés. | Plan, matrice, suivi et index du cycle |

Les tests qui créent un dépôt Git temporaire et les intégrations actives ne sont pas exécutés. Les fixtures associées font l’objet d’une lecture statique. Aucune attestation réelle, preuve de promotion ou autorisation de livraison ne résulte de ces essais. La revue indépendante des originaux reste nécessaire pour la provenance des témoins, l’exhaustivité du lot et la surveillance hôte et moteur.

## Relecture finale

02 h 03 à 02 h 05, r2 indépendant favorable sur les quatre critères. Contrôle de la paire dans ci/observations.py et du SHA demandé dans tools/deploy_local.py. Les assertions des deux nouveaux tests isolent les défauts. La [sonde complémentaire](plafond.md) vérifie séparément le plafond par branche suggéré par r2. Le parent a vérifié le contenu du prompt contre plan.json et renommé la tâche en task-001-done.md. Aucun exemple HTTP.
