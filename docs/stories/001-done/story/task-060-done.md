# Tâche #060 - Story #001 : Vérifier l’écoute locale hors conteneur

## Objectif
Confirmer ou infirmer le risque d’écoute générale du lancement hôte documenté, sans présumer une exposition distante.

## Contexte
- Story #001 : [Projets et actions](../story.md) C4
- Constats : M36
- Fiche : [M36](../validation/20261221-161835-a9341fc/M36.md) - P1
- Responsable : fix_backend
- Relecteur : qa_securite
- Dépend de : Aucune
- Référence a9341fc avec état local et [seuils du cycle 011](../cycles/011/qualite.md).

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. Rédiger code, commentaires, exemples de code, tests et messages de commit en anglais. Conserver les explications fonctionnelles en français et préserver les historiques.

Sur copie et réseau isolés avec données synthétiques, lancer d’abord `.\gradlew.bat quarkusDev`. Relever profil, surcharges, propriété effective et adresse réelle du processus Java via `Get-NetTCPConnection -State Listen -OwningProcess $javaProcessId` après identification de son PID. Ne faire aucune requête distante ni exposer le poste. Si la boucle locale est déjà garantie par défaut, fournir les preuves sans mutation produit. Sinon limiter par défaut l’écoute hôte à la boucle locale.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| src/main/resources/application.properties | Vérifier et corriger si confirmé | Restreindre la valeur hôte par défaut. |
| Dockerfile, compose.yaml et compose.ui.yaml | Lire | Préserver les différences entre écoute interne et publication. |
| src/test/java/org/jaalon/iacockpit/ | Ajouter si confirmé | Contrôler le chargement de la configuration hôte sans surcharge de test masquant le défaut. |

### Signatures / Structures
Comparer `quarkus.http.host` à la surcharge JVM du Dockerfile sur 0.0.0.0. Maintenir la publication Compose 127.0.0.1:8080:8080 et son retrait dans la pile UI.

### Tests à implémenter
Exiger uniquement la boucle locale en IPv4 ou IPv6 sur l’hôte sans surcharge. Sur copie isolée, forcer une valeur générique toutes interfaces et démontrer l’échec du contrôle, puis son succès après restauration. Prouver séparément la disponibilité interne du conteneur et les publications attendues. Arrêter le lancement hôte avant les autres contrôles.

### Critère de fin - tests verts (obligatoire)
Depuis la racine avec Java 21, Docker isolé et PostgreSQL jetable, exécuter en série `.\gradlew.bat build --warning-mode all`, `docker compose config --quiet` puis, avec qa_execution, `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`. Joindre la preuve distincte de l’écoute hôte.
Exiger les codes 0, Checkstyle et tests verts sans suppression, désactivation ni régression. Vérifier le profil IntelliJ Project Default sans exclusion et exiger zéro diagnostic ciblé. Renommer en `task-060-done.md` uniquement après validation complète et relecture indépendante.

### Documentation
Consigner les mesures avant et après dans le reçu et transmettre à story-docs en fin de story les modes de lancement vérifiés, les adresses constatées et les limites liées aux surcharges. Contrat HTTP inchangé, aucun exemple .http requis.
