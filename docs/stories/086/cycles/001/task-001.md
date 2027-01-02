# Tâche 001 · GO après reprise

Base 4406f0edffcdc851df7b02df3bf63981b093ad1e, arbre de travail du 2 janvier 2027, heure de Paris. Les [critères C1 à C4](../../story.md) couvrent le parcours automatique sans droit de fusion ou déploiement. Tâche initiale inchangée, empreinte SHA-256 42da71c8658c7194c378e7e5090265c1bed9da53fb12b985a8e8b6c566d24858.

## Missions

- a861, réalisation à partir de 13 h 46, environ douze minutes avec la reprise. Python 3.13, Git, SQLite, unittest. Le mode PR absent rendait l’option ambiguë (2) et le précontrôle était introuvable (1). Premier passage de 13 tests réussi. Un essai intermédiaire a classé un refus BLOCKED au lieu de FAIL. Non reproduit ensuite, y compris cinq répétitions dans une passe de 46 tests avant reprise.
- r861, lecture indépendante à 13 h 53 puis 13 h 57, environ trois minutes cumulées. Premier avis NO GO. Dérive de cible pendant la confirmation reproduite en mémoire. Le rapport expurgé ne suffisait pas au lecteur de déploiement. L’ouverture du registre pouvait écrire. Le coordinateur a étendu le périmètre au registre avant la reprise. Le même auteur a fait l’unique reprise, écart à la rotation préconisée. Le lecteur distinct a revérifié les quatre fichiers et testé en mémoire dérive, expiration et succès stable. GO après reprise.
- Coordination, guides, consignes, référencement dans le plan, suivi et sonde TLS. Modèles non attestés. Aucun accès aux preuves de production par les agents.

| Fichier | Objet Git testé après reprise |
| --- | --- |
| ci/attestation_client.py | 9c129fb62765d4fd75ea252c3038b70d2fb30d01 |
| ci/evidence.py | 1be7cffa412e2576a6e6df95c0fc2548d04a9368 |
| ci/registry.py | 7e67b7abfb81c233c5150e9fd6d6f3b60764c6d7 |
| ci/test_attestation_client.py | 5f4bdc4e9d2211d02febf8e3c5b53fe19cd3ee03 |

## Résultats

Trois reproductions en échec avant correction. Après reprise, 17 tests réussis en 47,708 s et deux migrations historiques réussies. Compilation des quatre modules et contrôle des espaces réussis.

```text
python -B -m unittest -v ci.test_attestation_client ci.test_broker.PromotionTests.test_cli_separates_history_review_and_eligibility ci.test_deployment.DeploymentTests.test_promotion_only_never_queues_or_approves_configured_test
python -B -m unittest -v ci.test_ci.MonitorTest.test_job_rename_preserves_v4_attempts ci.test_ci.MonitorTest.test_returning_target_after_v6_migration_is_reserved_once
```

Sonde ponctuelle du coordinateur après correction avec PromotionFixture, registre temporaire, Jenkins simulé et serveur HTTPS sur port éphémère de boucle locale. OpenSSL a créé une autorité jetable et deux certificats. Le client et le serveur ont exigé l’authentification mutuelle. Même liaison pour six passages. Attente (2), succès répété (0 deux fois, même ressource et JSON privé lisible par le format de déploiement), refus (2), révocation au dernier GET (2), réponse expirée (2). Aucun condensat de revue dans la sortie. Essai initial de redirection du port corrigé dans la sonde. Aucun certificat ni reçu réel créé.

Le précontrôle sur le poste sans installation d’émission renvoie BLOCKED (2). Seul un service indépendant qualifié peut vérifier la PR, maintenir l’unicité persistante et émettre en exploitation. La sonde locale ne qualifie aucun service. Le détail des contrôles figure dans la [matrice](../../non-fonctionnel.md).
