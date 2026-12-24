# 004 · Inspection partielle

Le 23 décembre 2026 de 14 h 18 à 14 h 44 CET, a031b4 (fix_outillage, modèle non relevé), story/031-gateway bf0c614 avec incrément local. B02 exige une couverture complète et zéro diagnostic. Écritures limitées à build/validation/031-002-b02. Voir evidence.md pour les commandes, paramètres et horaires, proof.txt pour les traces, stopped.txt pour les trois arrêts autorisés par le parent (76280, 72796, 77444). Aucun changement produit ni réglage utilisateur.

39 chemins conformes au manifeste, retrait inclus. Gradle 9.9.4 et Java 25, gradlew.bat --version et génération offline des trois modules code 0. IDEA 2026.3.2, profil Project Default de HEAD, JBR et SDK 25. Warmup code 0 avec 130685 fichiers indexés, JPS charge trois modules. Synchronisation Gradle native non prouvée. Les réglages Git SQL et JPA rétablis dans la copie isolée invalident les premiers diagnostics SQL. Les trois contrôles inspect.bat -v2 -scope terminés entre 14 h 36 et 14 h 40 renvoient 0.

Comptage du coordinateur dans coverage.csv et findings.csv. Analyse attestée pour 37 des 38 fichiers présents. 26 WARNING sur dix fichiers (15 unused, 5 JpaDataSourceORMInspection, 2 ConstantValue, 2 SqlSourceToSinkFlow, 1 SameReturnValue, 1 CdiInjectionPointsInspection). Aucun ERROR ou WEAK WARNING sur cette partie. 36 diagnostics hors cible. Aucune conclusion globale possible. La fin de traitement de gateway.test.ts manque après délais répétés sous Node 24 puis 22.20.0. Aucun plugin dédié PS1 identifié. Limites Full Line et Air persistantes. Aucun assouplissement de règle. Tâche ouverte, relecture en attente.

## Relecture indépendante

r031b4, qa_statique, vers 14 h 46–48 CET, lecture seule. 38 empreintes et retrait confirmés. Profil Git d8c46b48 exact dans final et fixture. Trois exports terminés, couverture et compteurs confirmés par recomptage XML. Délais JS de 20 secondes, synchronisation Gradle native et extension PowerShell non attestées. Blocage confirmé. Aucun changement. Aucune nouvelle tentative à l’identique.
