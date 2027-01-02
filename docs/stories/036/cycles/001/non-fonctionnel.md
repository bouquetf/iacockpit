# Stratégie 036

[Référentiel O](../../../../specification/exigences-non-fonctionnelles.md) · [CA1–3](../../story.md) · [Matrice](qualite.md)
Tâche 001, incrément puis vague 4 et contrôle de traçabilité en vague 6. Les rapports JUnit, Checkstyle et la revue indépendante portent sur la même empreinte. Windows, Gradle du dépôt sous JDK 25, Git local, PostgreSQL 17 jetable iac036. Par scénario une passe déterministe sans préchauffage, deux rejeux, deux requêtes simultanées pour les courses. Zéro divergence ou fuite admise, aucune cible de latence. Budget inclus dans les 120 minutes.

- CA1–2, qa_securite. NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-004 NFR-S-006 NFR-S-007. Deux projets synthétiques, droits retirés et chemin interdit. Aucun effet indu, marqueur absent des erreurs et du journal, métadonnées corrélables, passage obligé par la passerelle.
- CA3, qa_robustesse. NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005. Échec atomique, reprise après changement A vers B, une seule trace, conflit divergent, indisponibilité sans repli.
- CA1–3, qa_statique et qa_architecture. NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009. Compilation, lint, frontières, revue SOLID DRY KISS YAGNI et régression pour toute correction.
- Pilotage, qa_trace. NFR-W-001 NFR-W-002 NFR-W-003 NFR-W-004 NFR-W-005 NFR-W-007 NFR-W-008 NFR-W-009. Vérifier sources, exclusions, arbitrages, réemploi des preuves valides, suites et remontée des antériorités.
- Pas de parcours graphique, d’entrée utilisateur web ou de CI modifiée. A, E et C hors périmètre. Mesures de performance et inspection IDE exploratoires. Aucun test d’intrusion.
