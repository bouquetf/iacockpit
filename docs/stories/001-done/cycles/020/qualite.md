# Story 001 — Seuils du cycle 020

Première tentative sur deux, quinze minutes par mission. Matrice, conception et contrôles obligatoires de [019](../019/qualite.md) maintenus, avec deux décisions explicites de l’utilisateur du 22 décembre qui remplacent pour cette story le seuil brut des prompts et de la validation.

- Examiner toutes les inspections avec leur sévérité d’origine. Toute erreur du périmètre, toute anomalie P0 ou P1 et tout risque important non résolu bloquent, quelle que soit l’étiquette. Examiner notamment corruption ou perte de données, droits, confidentialité, indisponibilité, régression métier, contrat, accessibilité essentielle et tests non exécutés. Une alerte potentiellement grave sans explication suffisante bloque. Les niveaux de priorité des anciennes fiches fondés sur le seul seuil brut sont à réévaluer sur les preuves.
- Les avertissements sans impact important établi après examen, améliorations et alertes faibles restent visibles avec justification et suite éventuelle. Distinguer inspections du produit, historiques et outils extérieurs à la story. Ne pas modifier le profil ni masquer les résultats. Voir les [sévérités IntelliJ](https://www.jetbrains.com/help/idea/configuring-inspection-severities.html).
- Autorisation spécifique de conserver en réserve l’avertissement bêta OpenAPI 3.1 si la reproductibilité, les tests et les vérifications de contrat passent. Aucun autre assouplissement des commandes de build ni des tests. Toute preuve obligatoire manquante reste bloquante.

Le contrôle porte sur l’incidence des diagnostics et sur les critères fonctionnels d’origine. Aucune dérogation générale pour les stories suivantes.
