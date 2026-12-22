# Tâche 061 — ouverte

Sur a9341fc, key61 (fix_backend) a aligné AuditLog.id sur Integer avec génération IDENTITY inchangée et ajouté AuditLogTest.java. ik61 (qa_increment) et rk61 (qa_robustesse) favorables au correctif. Aucun consommateur n’exige Long, la séquence PostgreSQL existante reste plafonnée à 2 147 483 647. Aucun changement de migration ni de contrat HTTP.

Sur deux bases PostgreSQL 17.12 jetables, neuve et avec historique synthétique, `.\gradlew.bat quarkusDev -Ddebug=false` reproduit le défaut asynchrone INTEGER/BIGINT malgré des sorties à 0. La commande `.\gradlew.bat test --tests '*AuditLogTest'` échoue avant (1), y compris dans la première version du test d’annulation. Le rollback explicite corrige ce second défaut du test. Après correction les deux démarrages ne signalent plus d’erreur de schéma, les deux tests passent sur chaque base. Empreintes SHA-256 identiques des deux audits et de quatre migrations. Réinsertion sans collision après annulation. Conteneur arrêté. Voir build/validation/key013.

`.\gradlew.bat build --warning-mode all` code 0 en Java 21, 98 succès sans omission dont 42 tests ActionResourceTest couvrant rejeu et refus, Checkstyle réussi. Avertissement de partage de classes JVM. Les deux fichiers sont sans diagnostic à la volée, confirmation par inspection globale attendue.
