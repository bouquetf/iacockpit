# Matrice figée avant réalisation

| Contrôle | Attendu | Écart bloquant localement |
| --- | --- | --- |
| Contrat Python et décision | Dossier complet accepté, manquant ou partiel bloqué, incident refusé | Faux succès, échec de régression ou preuve incohérente |
| Guide opérateur | Reprise sans altérer un original, cas documentaire inclus | Procédure invérifiable ou contournement |
| Compilation, revue et audit | Aucune erreur nouvelle, critères rapprochés des assertions | Erreur ou obligation sans preuve |

Voir [protocole](non-fonctionnel.md). Base 89fad75, Windows, Python 3.13.7, JDK 25.0.5.1. IAFlow 0.5.2, extensions locales reconnues. Le contrôle workspace confirme le checkout et JAVA_HOME. IDE non confirmé, Gradle non sondé et dépendances web absentes. Aucune compilation Java, UI, migration, API ni dépendance ajoutée. Pas d’installation. L’inspection JetBrains est recommandée sous errors-v1.

Plan local synchronisé dans build/validation-plan avec demande privée build/073. Seuls les contrôles Python sans effet externe et la revue documentaire sont exécutables. Exclure les fixtures créant même un dépôt Git temporaire. Aucune preuve de livraison, publication ou installation réelle ne peut être obtenue ici.
