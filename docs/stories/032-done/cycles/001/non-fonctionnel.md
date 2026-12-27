# Protocole pour C1–C3

[Exigences applicables](../../specification/exigences-non-fonctionnelles.md) aux tâches de la story

- NFR: NFR-A-001 NFR-A-002 NFR-A-003 NFR-A-004 NFR-A-005 NFR-A-011 NFR-E-001 NFR-E-007 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-004 NFR-S-006 NFR-S-007 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005 NFR-E-005 NFR-E-006

Créer puis renommer un projet vide, parcourir les états et retrouver droits, liens et révisions après redémarrage. Refuser un projet interdit et une révision périmée sans écriture. Injecter une dépendance interdite dans une fixture.

Sur données synthétiques, exécuter chaque scénario au moins une fois en local. Rejouer les mutations et comparer avant et après. Refuser toute perte, fuite, nouvelle erreur ou violation axe. Vérifier clavier, noms, focus, erreurs textuelles et contraste normal ≥ 4,5:1 sur ordinateur. Revoir imports, cycles et simplicité. Conserver un rapport par scénario avec versions et résultat dans build. L’auteur couvre les tests ciblés, le validateur confirme les parcours et les refus. Mesures exploratoires en ms et Mio après un passage à froid puis trois à chaud sans seuil ajouté. Pas de charge sur une instance partagée. Les règles W du référentiel gouvernent la validation.
