# Tâche #006 - Story #027 - Conserver les trois bilans avant démontage

## Objectif
Rendre chaque tentative consultable même si une autre échoue et refuser tout lot incomplet.

## Contexte
- Constats : B08
- P0 [B08](../validation/2026-12-25-1552-97325e7/B08.md), [perte du détail](../cycles/004/focus.md) et [mesures complémentaires](../cycles/004/complement.md).
- Dépend de : Tâche #002
- Nécessaire pour : Tâche #004
- Responsable : fix_outillage
- Relecteur : qa_statique
- [Story](../story.md), [conception](../conception.md), [qualité](../qualite.md), [seuils](../non-fonctionnel.md), C1 C3 C5 N1 N4.

## Prompt
Après mandat distinct, appliquer AGENTS.md et CONTRIBUTING.md. JDK 25 pour Gradle, compilation, tests et inspections. Code, commentaires, tests et commits en anglais. Aucun commit, envoi ou déploiement. Travail en série indépendant de #005. Docker et navigateur réservés au coordinateur.

Reproduire la perte du détail de la sonde jetable sur le modèle de 93685b22. Séparer lecture vérifiée par tentative et assertions globales. Conserver le défaut initial et restituer tous les résultats accessibles avant démontage, même si une assertion échoue. Maintenir le nettoyage sur toutes les sorties. Ne pas extrapoler aux archives de production.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| ci/qualification_metrics.py | Modifier | Échantillons, intervalles et verdict du lot |
| ci/qualify_probe.py | Modifier | Restitution sûre avant fermeture du contexte |
| ci/test_build.py, ci/test_broker.py | Étendre | Scénarios de lot et intégrité des pièces |

### Signatures / Structures
Partir de measured_batch(broker, starts, checks, markers), interval(cluster, broker, row, target, source, start, checks, markers) et concurrency(cluster, broker, checks, target, source). Préserver le retour de la ligne source en cas de succès pour probe(revision, copies, negative=False, concurrent=False, review_seconds=0). Examiner print_reports(folder, manifest) et print_browser(ui). Garder verified_passes et read_json avec empreinte attendue. Aucune lecture de secours non vérifiée.

Pour chaque tentative, fournir build, SHA testé, phase, motif public, empreintes, cas et trace disponibles. Justifier chaque indisponibilité sans inventer de mesure. Séparer détection depuis changement Git, admission, file, collecte en ms, somme des phases, durée Jenkins et intervalles réels. Ne jamais afficher de secret, sortie brute, DOM ou réponse réseau.

### Tests à implémenter
1. Trois demandes sur deux branches avec reprise de l'observateur. Injecter en test un échec navigateur du paquet combiné avec deux avances rapides vertes. Placer l'échec en premier puis en dernier. Exiger trois bilans expurgés avant démontage, deux succès individuels, défaut d'origine conservé et refus global.
2. Tester séparément rapport absent, substitution par champ, pièce remplacée, interruption et rejeu. Refuser toute preuve altérée ou incomplète. Contrôler la lecture après nettoyage à 80 et 120 colonnes. Zéro faux succès, fuite de marqueur factice, accès croisé ou ressource résiduelle. Vérifier séparément l'isolement des runners, applications et navigateurs simultanés avant d'attester crossAccess nul.
3. Témoin sain avec trois succès. Détection strictement sous 60 s hors arrêt, conserver le contrôle d'admission, 30 min cumulées au maximum par tentative reprises incluses, une exécution par branche au plus et deux au total. Tester les franchissements et préserver la vérification des pics. Une observation manquante bloque le verdict positif.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, Python 3.13 et Gradle 9.9.4, sur Jenkins et PostgreSQL jetables avec données synthétiques, exécuter en série :

- `python -B -m unittest ci.test_build ci.test_broker`
- `python -B -m ci.qualify_probe $revision --concurrency`

Définir $revision au SHA complet vérifié de la copie jetable contenant les changements. Rejouer sur deux copies froides en série, 4 CPU, 8 Gio et 10 Gio temporaires par runner, arrêt à saturation. Exiger 0 pour les tests et le lot sain, code non nul de la sonde lors de l'injection contrôlée sur copie jetable. Vérifier les trois bilans dans les deux ordres, sans neutraliser aucun test ni contrôle d'intégrité.

### Documentation
Joindre avant et après les versions, SHA, bilans expurgés par tentative, durées, dispersion et nettoyage. Transmettre à story-docs les limites des mesures et la lecture des échecs pour ci/README.md. Seul le coordinateur renomme en task-006-done.md après tests verts et revue indépendante.
