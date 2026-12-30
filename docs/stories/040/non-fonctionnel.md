# Protocole avant réalisation

[Référentiel](../../specification/exigences-non-fonctionnelles.md), [contrôles et budget](qualite.md), tâche 001, C1 à C3.

NFR-E-007 NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-004 NFR-S-006 NFR-S-007 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-W-001 NFR-W-002 NFR-W-003 NFR-W-004 NFR-W-005 NFR-W-007 NFR-W-008 NFR-W-009

- S1 à S4, S6 et S7, R1 à R4. Sur deux projets fictifs, un essai par scénario HTTP avec droits distincts. Aucune fuite de marqueur dans refus ou journaux, aucune mutation refusée, un seul effet tracé au rejeu. Vérifier la frontière, la concurrence de deux requêtes sur une clé, la reprise après indisponibilité, les anciens documents et les identifiants. Rapports JUnit et revue défensive par qa_increment et qa_securite.
- E7. Un parcours Playwright API avec deux entretiens, échec puis correction puis GET, toutes assertions vraies. Pas de rendu modifié, donc clavier, axe, zoom, focus et capture sans objet.
- Q1, Q6, Q7, Q9. Rapports statiques et tests, revue SOLID, DRY, KISS, YAGNI et frontières sans cycle. Toute correction automatisable appelle un test. W1 à W5, W7 à W9. Relier exigences, tâche et preuves, exclure les explorations des blocages, réserver la finale et signaler les antériorités prouvées. Contrôle qa_trace.
- Une exécution locale Windows par phase, sans préchauffage pour les assertions fonctionnelles, deux workers Gradle maximum, une base éphémère. Durée et dispersion de performance exploratoires, aucun seuil de latence prescrit. Inspections IDE et analyse de dépendances recommandées. CI, promotion, changements de mécanismes de restauration et R5 hors périmètre. Conserver les empreintes, rapports expurgés et inventaire iac040. Aucun test sur un service partagé.
