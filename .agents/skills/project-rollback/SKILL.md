---
name: project-rollback
description: Préparer la reprise du service local après un incident de déploiement.
---

Suivre la section [Incident et reprise](../../../docs/guides/deploiement-local.md#incident-et-reprise).
Relever la révision, le reçu, le précédent identifiant d’image et les migrations
appliquées. Vérifier la disponibilité de l’image et sa compatibilité avec la base
actuelle. En cas de doute, suspendre et préparer une restauration sur copie.
Soumettre la cible, la configuration et le risque à l’utilisateur. Attendre
un accord distinct avant intervention. Préserver le volume et les autres services.
Contrôler l’image réelle, la base, la santé HTTP et les parcours après reprise.
Ne jamais présenter la version restaurée comme la dernière intégration.
