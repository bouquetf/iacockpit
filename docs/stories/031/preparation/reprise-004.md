# Reprise demandée le 23 décembre 2026 à 14 h 12

Cible story/031-gateway à bf0c614 avec incrément local. Bilan du cycle 001 transmis. Le plan propose 003 et 004 indépendamment. Aucun nouveau cycle engagé.

- 003 reste bloquée sans SHA intégré de 026 et sans runner cbff5ff6 identifié. Node 22.20.0 seul ne répond pas au critère.
- 004 dispose d’une piste locale. Le script installé inspect.bat appelle idea.bat inspect. Le lanceur accepte IDEA_PROPERTIES et IDEA_VM_OPTIONS propres au processus. Le JBR embarqué et Java local sont en 25.0.5.1. La configuration du projet déclare temurin-25 et les modules racine, foundation et gateway. Le profil local ajoute Eslint WARNING. Le manifeste build/validation/031-002-final.json est présent.
- Action différente à confirmer avant ouverture de série : sonder le démarrage CLI hors projet sur des chemins config, system, plugins et log neufs et distincts, sans fermer ni modifier une instance personnelle. Si la sonde réussit, préparer un export équivalent du candidat sur copie isolée à empreintes identiques avec le profil de HEAD. Vérifier JVM Gradle, SDK, import, plugins, fin d’indexation et couverture nominative. Les nombres de diagnostics restent inconnus.

Contrôles du coordinateur en lecture seule sur le produit : git worktree list, status, diff local et indexé, cycle.py plan 031, lecture des lanceurs et versions, vérification du registre 001 réussie. En attente de capacité pour la sonde indépendante.

## Preuve nouvelle et décision de reprise

Mission probe031, qa_execution en contexte séparé, modèle non relevé. À 14 h 14 min 35 s le 23 décembre, inspect.bat sur projet synthétique isolé, durée 34,30 s, code 0. IntelliJ 2026.3.2 IU-263.9005.84, JBR 25.0.5.1. Dossier local build/validation/probe031-23d50a, voir evidence.txt, timing.json et output/JsonDuplicatePropertyKeys.xml. Les quatre chemins isolés sont confirmés. head.xml correspond au blob Git d8c46b48e667d2b818b157c8e4864590f9a9f273. Les deux WARNING attendus ont été rapportés pour le doublon JSON. Accès registre Full Line refusé et chemin de session Air indisponible. Aucun changement produit constaté. Le démarrage et le chargement du profil sont démontrés, la couverture du candidat reste à vérifier.

La demande explicite de reprise et cette preuve justifient une nouvelle série sur 004 via CLI isolée avec profil de HEAD. 003 conserve son prérequis. Le cycle 001 reste intact.
