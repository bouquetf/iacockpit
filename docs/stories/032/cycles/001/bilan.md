# Story 032 · Cycle 001 · GO avec réserves · RENDRE_AVEC_RESERVES

Première tentative sur deux, sans cycle antérieur. Environ 56 min entre le plan et le verdict selon les horodatages locaux. [Validation](../../validation/2026-12-27-1321-7fba426/index.md) de story/032 sur 7fba426. [Suivi et preuves](suivi.md).

## Projets et espaces de travail

Le module workspace gère les projets. Le serveur assemble les lectures avec les actions. Créer, renommer puis rouvrir un projet préserve son identité, ses droits et ses liens après redémarrage PostgreSQL. Seule tâche prévue, 001 est terminée après une reprise des sondes CI dans le périmètre étendu.

Les trois critères et seuils obligatoires passent. L’audit confirme 143 tests Java, 80 web, 44 Chromium, six contrôles axe et quatre diagnostics sur quatre. Les preuves ciblées de persistance et de compatibilité complètent ces suites. Les 35 fichiers clients restent identiques. Python compte 94 succès sur 100. Le manque de réseaux Docker a empêché six sondes Jenkins historiques sur bf0c614. Un sous-réseau dédié a permis de valider l’interface.

## Décision proposée

Préparer la livraison ou suspendre. Aucune correction produit ouverte. Réserver de la capacité réseau et reprendre les six sondes avant qualification CI. Coordonner les modules communs avec #033. [Guide](../../../../functional/032.md) et [journal](../../../../../CHANGELOG.md) vérifiés.

## Portée

Certaines revues spécialisées ont partagé le contexte du validateur indépendant. Aucun dépassement de mandat constaté. Le verdict porte sur les modifications locales. Actualiser sur master (0745fbc observé) et revalider avant livraison. Le choix humain reste requis avant la suite.
