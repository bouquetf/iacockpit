# Construction isolée du SHA

Proposition du 23 décembre 2026 pour compléter [ADR 002](../../../../architecture/adr-002-jenkins-local.md). Périmètre ci, sans changer le contrat des applications ni déployer. Le [cadrage](qualite.md) associe C1 à C6 aux preuves attendues.

## Responsabilités et flux

C1 et C2. Conserver l’admission v1 et les jobs de confiance. Jenkins garde la file, les délais et l’ordre des étapes. Un agent envoie au courtier local une demande bornée par étape via un canal distinct par agent. Le courtier de confiance installé hors du dépôt est le seul composant de construction autorisé à piloter le moteur. Il authentifie l’agent, lit le registre 025, attend la correspondance exacte du job actif, de la référence et de la tentative avec le SHA admis, refuse les ordres inconnus, rejoués, hors séquence ou expirés. Aucune commande, image ou destination libre. Une relance crée une autre tentative. Aucune interprétation de fichier du candidat par le poste.

Extraire uniquement les objets Git du commit exact. Refuser liens, sous-modules, chemins ambigus, archives et volumes excessifs. Transférer vers un espace neuf sans dépôt .git, contexte du poste, clé ou montage partagé. Préparer séparément depuis une référence de confiance une image verrouillée avec Java 25, wrapper Gradle et caches de dépendances, npm, générateur et outils nécessaires. Vérifier l’intégrité du wrapper avant emploi. Les dépendances absentes bloquent la tentative. Utiliser un réseau interne par tentative limité au runner sans privilèges et à PostgreSQL 17 jetable, sans publication, socket, contrôleur, accès hôte ou route sortante. Limiter temps, mémoire, processus et taille des sorties.

C3 et C6. Jenkins ordonne structure, compilation, conventions et vérifications TypeScript et ESLint avant les tests Java et Flyway, Vitest puis comparaison du contrat et build complet. Produire au besoin un serveur intermédiaire sans le déclarer livrable. Comparer intégralement le client attendu et la génération dans un dossier vide, y compris les ajouts et suppressions. Ne pas se fier à git diff seul. Tester le paquet final et relier le diagnostic au module fautif et aux consommateurs. Les scripts de l’agent et les règles de décision proviennent de la version de confiance.

## Résultats et reprise

C4 et C5. Enregistrer un manifeste JSON v1 par tentative avec job, construction Jenkins, version de pipeline, identifiant, SHA demandé et testé, outils, étapes (id, status, durationMs, reason, report, sha256) et composants (name, path, sha256). Statuts PASS, FAIL, BLOCKED ou SKIPPED motivé. Aucun saut obligatoire ne permet le succès. Mesurer hors du candidat. N’accepter que des fichiers réguliers autorisés sans lien. Contrôler et borner les fichiers avant archivage, expurger les diagnostics, recalculer les empreintes des octets collectés. Conserver la sortie JSON de status et le lien Jenkins, y compris le dernier état connu en panne. Rendre les états et motifs lisibles sans couleur, vérifier à 80 et 120 colonnes. Nettoyer uniquement les ressources possédées, même après interruption. 027 consolidera les preuves, 028 utilisera les mêmes octets.

Gradle directement sur l’agent exposerait sa clé. Monter le socket dans Jenkins étendrait ses droits au poste. Un second ordonnanceur ferait concurrence à Jenkins. Le courtier limité ajoute une installation locale et un contrôle de disponibilité. Revenir au pipeline de métadonnées après suspension des admissions et drainage, préserver registre et archives et bloquer toute promotion.

## Arbitrage après revue

Utiliser une boîte de messages par agent, sur volume Docker distinct monté exclusivement sur cet agent et lu via le moteur par le courtier. Authentifier la provenance par le canal et corroborer le job actif. Après interruption, réconcilier les ressources étiquetées avec les tentatives actives et rejeter tout message périmé. Ne jamais relancer une étape ambiguë. Le comparateur de confiance travaille hors Git sur deux arbres séparés, sans utiliser verify:api qui suppose un dépôt et superpose les fichiers.
