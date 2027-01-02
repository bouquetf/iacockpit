# Story 036 · Cycle 003 · GO sans réserve

[Décision RENDRE](resultat.json) après accord B et nouvelle série. Tentative 1 sur 2, seul cycle autorisé. Environ 30 minutes le 30 décembre 2026 à partir de 01 h 56 CET sur 120 disponibles. Aucun écart de mandat, reprise corrective, blocage externe, cause répétée ou dépassement.

Les deux réserves facultatives du [cycle 002](../002/bilan.md) sont levées. Six tests supplémentaires vérifient que le relecteur retrouve exactement les consignes demandées et que le catalogue conserve les profils valides. Seuls quatre fichiers de test ont changé dans le code. Service, contrats et interface inchangés. Aucun raccordement de session avant #037.

- [004](task-004.md) vérifie séparément le schéma, la demande et le manifeste. Une demande de 17 références échoue avant toute lecture et sans journal. Un manifeste de 17 est rejeté avant les documents même si une seule référence est demandée. À 16, les 19 documents reviennent dans l’ordre attendu après 21 lectures au même SHA. La reprise conserve une seule trace. Contrôles rapides 36/36 en 22 s, parcours 2/2 en 56 s.
- [005](task-005.md) isole le mode Git de profile.yaml à chemin et contenu identiques. Le catalogue accepte 100644 et 100755, signale et refuse le lien symbolique 120000 sans masquer les autres profils. Contrôles rapides 37/37 en 30 s, parcours 2/2 en 45 s.

L’[audit indépendant](../../validation/20261230-0208-a9f96ce/index.md) valide 3/3 critères et 23/23 obligations sur story/036, base et HEAD a9f96ce, candidat local ebe32fe9, révision 9. B01 et B02 restent résolus. Relectures et validation en contextes distincts, registres du [cycle](missions.json) et de [l’audit](../../validation/20261230-0208-a9f96ce/missions.json) contrôlés. Aucun défaut révélé, aucune fiche créée, tâche ouverte ou reportée.

Suite finale fraîche sous JDK 25, 223 succès sur 28 XML sans erreur, échec ni omission. Les 217 tests du cycle 002 et les six ajouts sont présents, dont au total 23 InstructionTest, 14 ProfileTest et deux InstructionJourneyTest. Les contrôles ciblés sont inclus. 42 tâches Gradle en 144 s, PostgreSQL 17 jetable arrêté. Frontières et paquet vérifiés. Quatre comparaisons errors-v1 sans régression face à la référence conservée de 001. Les 28 avertissements Vert.x sont communs aux deux versions.

Conserver les révisions Git approuvées. Surveiller la durée des lectures et l’attente du verrou projet, sans objectif de latence fixé. Pas de mesure de charge, d’inspection IDE, de parcours graphique, de lancement autonome du paquet ou de session réelle.

[Guide fonctionnel](../../../../functional/036.md) et [changelog](../../../../../CHANGELOG.md) vérifiés après GO, inchangés faute d’effet utilisateur nouveau. Le guide conserve son lien de preuve du cycle 002, voir [suivi](suivi.md).

Arrêt local sans livraison. Maintenir la pause ou demander séparément la préparation de la livraison de story/036 vers master. Jenkins sur la révision publiée et un nouvel accord humain restent requis avant fusion.
