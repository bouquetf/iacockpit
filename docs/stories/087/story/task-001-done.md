# 001 – Identité technique persistante

- Dépend de : Aucune
- NFR: NFR-S-002 NFR-S-006 NFR-R-005 NFR-Q-001 NFR-Q-006 NFR-Q-009 NFR-C-006 NFR-C-007 NFR-C-010 NFR-W-001 NFR-W-002 NFR-W-005 NFR-W-007 NFR-W-008

Créer la préparation idempotente et les tests C1, C4. Une seule identité mTLS avec certificats serveur et client, aucune habilitation ni clé d’autorité persistée. Hors dépôt, génération atomique et vérification au réemploi. Ne pas renouveler silencieusement une identité invalide. Vérifier la concurrence et les sorties.
