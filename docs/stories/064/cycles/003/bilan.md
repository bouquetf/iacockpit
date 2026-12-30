# Story 064 — cycle 003 — NO GO

Le 30 décembre 2026 de 02 h 00 à 02 h 32 environ jusqu’au verdict, sur 120 minutes disponibles. Tentative 1 sur 2 de la nouvelle demande B, limitée à un seul cycle. La décision [CONTINUER](resultat.json) nécessite un nouveau mandat. Aucun blocage externe, épuisement du budget ou retour d’une cause du cycle 001.

## Ce qui change depuis le cycle 002

Le [GO avec réserves de 002](../002/bilan.md) reposait sur 222 méthodes réussies. Les quatre blocages B01 à B04 restent levés sur les cas revalidés. L’[audit indépendant](../../validation/20261230-0229-a9f96ce/index.md) identifie un nouveau blocage P1, [B05](../../validation/20261230-0229-a9f96ce/B05.md). Sur doubles, l’opérateur peut recevoir une confirmation de restauration malgré des champs de type incorrect. Le test recalcule la référence pour isoler le contrôle de structure. Une modification isolée du manifeste reste détectée. Aucune perte réelle démontrée.

Les deux tâches du [plan](plan.json) sont abordées. Seuls des tests et documents ont été ajoutés. Aucun changement de produit, de format, de chiffrement ni de configuration.

- [006 reste ouverte](task-006.md). Les tests vérifient le manifeste, la référence, les reçus de mise en service et les incidents Docker. Une reprise ciblée a étendu la couverture de cinq à huit refus manquants. Les comparaisons entre types numériques et les métadonnées non contrôlées expliquent le faux succès.
- [007 est clôturée](task-007.md). La sonde mesure la capture de production et vérifie que la copie conserve l’état initial tandis que l’écriture concurrente aboutit après libération. Voir le [protocole et les limites](../../limites.md).

## Vérifications

Sur `story/064`, base `a9f96ce`, candidat r25 `0dd820cb`, quatre critères sont couverts sur la configuration standard. CA4 échoue. R4, R5 et Q9 restent à revalider.

| Vérification | Résultat |
|---|---|
| [Suites Python](preuves.json) | 18 modules relancés séparément sans cache. 233 méthodes réussies sur 234 en 244,719 s cumulées. Récupération 33/33, déploiement 16/16, contrats 11/12 avec huit sous-tests en échec dans une seule méthode. Aucun test ignoré signalé. |
| Recette PostgreSQL 17 et catalogue | 34,984 s. Après interruption de B, récupération de A sans source, comparaison après redémarrage, témoin intact, accès TEST refusé et inventaires finaux vides. |
| [Sonde r23](mesures.json) sur entrées applicatives identiques | 49,739 s. Pour 100, 10 000 et 100 000 événements, de la mise en attente à RETURNING, 2,412, 2,617 et 2,992 s. Pics source de 87,9, 90,2 et 187,1 Mio. Un essai par taille, sans seuil de performance. |
| Comparaison CPython errors-v1 | Aucune erreur ni alerte sur 36 puis 43 fichiers. Durée totale inconnue. |

La finale réservée est inéligible après l’échec obligatoire. L’aide CLI provient de 001. Inspection JetBrains non mesurée, application Java et interface web hors périmètre. Données synthétiques uniquement, sans bascule réelle. Le [suivi](suivi.md) et les [26 missions](missions.json) distinguent auteurs, relecteurs, audit et bilan. Pas d’écart de mandat identifié. La configuration initiale du hook Git partagé a rencontré un refus d’accès, sans élévation pour le modifier. Les copies figées gardent les liens relatifs de leur dossier initial, consulter la [matrice](../../qualite.md) et les [exigences](../../non-fonctionnel.md) originales.

## Suite et décision

La [tâche 008](../../story/task-008.md), P1 sans prérequis, revient à `fix_backend` puis `qa_robustesse`. Valider le format avant toute création de cible, préserver les assertions de 006 et couvrir les champs obligatoires absents. Exiger huit refus explicites sans fuite ni cible créée, préserver les variantes Compose et promue, puis revalider 006, la recette et la finale.

La réponse perdue après création est couverte. L’indisponibilité simulée préserve les témoins. Le harnais a dû réconcilier séparément un volume apparu après le dernier inventaire, sans alerte spécifique. La corrélation des créations tardives reste améliorable. Une redéfinition personnalisée de l’hôte de base reste une hypothèse hors configuration standard. Le [guide fonctionnel](../../../../functional/064.md) et le [journal](../../../../../CHANGELOG.md) de 002 restent inchangés sur NO GO.

Arrêt local sans livraison. Le choix reste ouvert entre autoriser la correction 008 et sa revalidation sur `story/064` ou maintenir la pause.
