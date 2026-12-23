# Décision du 22 décembre 2026 — migration Jenkins

Appliquer [ADR 002](../../architecture/adr-002-jenkins-local.md). Le responsable a retenu un projet Compose autonome avec un contrôleur LTS sans exécuteur, deux agents et des réseaux et volumes propres. Le premier incrément ne fait qu’attester la prise en charge du SHA. Aucun checkout ou build applicatif avant #026.

L’adaptateur Git local de confiance soumet par API un job de branche avec alias, ref, SHA, identifiant stable et parent facultatif. Une seule source d’autorisation des jobs. Le registre d’admission conserve les demandes et la corrélation après réponse perdue. Jenkins gère la file, les délais, la sérialisation par branche, l’exécution et les rapports. La CLI montre les états refusé, en attente, en cours, terminé et indéterminé, avec le lien Jenkins disponible. Arrêt et relance restent explicites.

Les tâches 001–004 et cycles 001–002 concernent le prototype SQLite v3. Les preuves restent rattachées à ce prototype. Conserver les données de l’opérateur et arrêter l’ancien observateur avant bascule, sans rejouer l’historique. Remplacer son exécuteur et son ordonnanceur. Requalifier B03 et M02 en scénarios de régression sur la pile réelle et renouveler Q01 sur le contenu final. Toute restauration suit l’ADR. Aucune clôture déduite du changement de moteur.
