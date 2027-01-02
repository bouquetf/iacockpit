# Contrôle complémentaire avant intégration

Le 2 janvier 2027 sur la [PR #106](https://github.com/bouquetf/iacockpit/pull/106), base e579067f9839f49d97b037e3b004e1c8209be879. La revue de l’émetteur a montré que la synchronisation Git au cours de la vérification peut dépasser cinq secondes. Le précontrôle reste à cinq secondes. Les opérations sur la ressource disposent de 120 secondes sans modifier leur durée de validité.

- c862, vers 14 h 28, environ deux minutes. Le nouveau test test_only_attestation_requests_allow_time_for_synchronous_promotion échoue avant correction (5, 5, 5 au lieu de 5, 120, 120). Après correction, `python -B -m unittest ci.test_attestation_client` réussit avec 16 tests en 33,685 s sur profil temporaire. Objets ci/attestation_client.py 05241f2413846986a6bf2b408f55af78868a17fe et ci/test_attestation_client.py 8cc3efd7cdb0d2c8dfc7756be07a7fe62b50e65b.
- r862, avis favorable indépendant vers 14 h 30 en moins d’une minute. Simulation de la limite de fraîcheur après attente. Réponse expirée refusée, réponse encore valide acceptée. Aucun changement de droit. Les modèles et coûts ne sont pas attestés.
- Coordination, vérification mTLS en boucle locale avec le serveur en préparation, autorité et Jenkins synthétiques. PUT en 5,71 s et GET en 5,70 s acceptés. Après révocation puis redémarrage, ancien résultat favorable refusé. Guide actualisé.

Le bilan précédent reste historique. La qualification de la nouvelle tête, l’attestation de production, la revue et la décision de fusion restent à obtenir.
