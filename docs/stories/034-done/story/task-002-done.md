# Tâche #002 - Story #034 : Isoler le port de test du runner

## Objectif

Tous les tests, dont StartupTest et les dix LocalChatTest, s'exécutent et passent sans propriété externe.

## Contexte

- NFR: NFR-Q-009 NFR-S-006
- [Story 034](../story.md), C1–C3, suite complète W7, tâche 001 terminée
- [Fiche B01](../validation/2026-12-27-1332-7fba426/B01.md)
- Constats : B01
- Priorité : P1
- Responsable : fix_backend
- Relecteur : qa_robustesse
- Dépend de : Aucune
- Aligné sur : [protocole](../non-fonctionnel.md) et [qualité](../qualite.md)

## Prompt

Après mandat explicite, lire AGENTS.md et CONTRIBUTING.md. Travailler en anglais pour le code, les tests et les commentaires avec JDK 25. Aucun commit ni publication. Confirmer le constat sur le candidat avant toute modification. Si le défaut a disparu, transmettre la preuve sans changement inutile.

Le test ciblé seul passe selon build/test2.log. En suite complète, StartupTest échoue avant contrôle de santé. Quarkus exige iacockpit.chat.port (SRCFG00014 dans build/test-results/test/TEST-org.jaalon.iacockpit.StartupTest.xml:20–26). Sur 150 tests, un échoue et 118 sont ignorés, y compris les dix LocalChatTest. Le port est injecté comme obligatoire alors que la ressource ne démarre que pour sa classe. Le défaut concerne la configuration de test.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| src/test/java/org/jaalon/iacockpit/chat/LocalChatTest.java:25–31 et LocalChatRunner.java:34 | Modifier uniquement les tests concernés | Isoler le port de test du runner |

### Signatures / Structures

LocalChatRunner.start() retourne Map<String,String>. LocalChatTest.calls() lit le compteur du faux serveur. Conserver un port dynamique de boucle locale strictement réservé au test et résoudre sa valeur uniquement quand la ressource est active. Aucun port de repli réel ni configuration globale.

### Tests à implémenter

Sans définir IACOCKPIT_CHAT_PORT, démarrer StartupTest et LocalChatTest dans la même suite. Vérifier la santé hors profil et l'usage exclusif du faux serveur pour le dialogue. Exiger zéro appel sur refus, un sur succès ou panne, réponses distinctes sous concurrence et reprise après délai.

### Critère de fin - tests verts

Depuis la racine sur données synthétiques et services jetables, sans accès au runner partagé, exécuter .\gradlew.bat test --tests "*StartupTest" --tests "*LocalChat*" puis .\gradlew.bat build --continue --warning-mode all. Exiger code 0 sans suppression ni désactivation de tests. Consigner le rapport, les compteurs avant/après et les limites. Renommage en task-002-done.md réservé au coordinateur après validation indépendante.

### Documentation

Restituer les preuves au suivi du cycle pour la revue. Aucun changement de contrat API. Réserver la documentation fonctionnelle au workflow de livraison.
