# Tâche 005 · Ouverte

[Critères et commandes](../../story/task-005.md) · [Missions](missions.json)

a635 story_realisation, r635 qa_accessibilite, reprise retry635, check635 favorable à l’essai et verify635 qa_increment défavorable à la clôture. ci/test_build.py et ci/test_cluster.py. Sur les 17 empreintes CI conformes, contrôles du critère sous JDK 25 réussis, dont 17 tests de rapports, Node, Groovy et workflow, build/reprise/retry005/codes-final.log. Le [suivi](suivi.md) précise les configurations, commandes et durées. Métadonnées et interruption au vert à 320 et 1280 px, clavier et pointeur, zéro violation axe sur les rapports testés. L’historique échoue sur la couverture web absente. La suite intégrale et les garanties restantes ne sont pas établies. La tâche globale 001 reste ouverte.

La comparaison errors-v1 passe sur quatre paires après contrôle des sources couvertes identiques. Le diagnostic complémentaire sur la copie Windows de 0178e43 sous Node 24, deux fichiers Vitest et 36 réussites, produit quatre fichiers V8 de 2 324 791 octets au total sans URL de module web/src. Voir build/reprise/v8-diagnostic.json à la racine principale. Ce relevé est distinct du runner Linux du scénario. Il reste à départager filtrage des URL, absence de données des workers et échec de lecture bornée en conditions réelles. Ne pas assouplir les assertions ni le verdict #027.

NFR-A-001 NFR-A-002 NFR-A-003 NFR-A-004 NFR-A-005 NFR-A-011 NFR-E-001 NFR-E-007 NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-006 NFR-R-001 NFR-R-002 NFR-R-004 NFR-R-005 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011
