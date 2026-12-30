# Reçu 001 — sauvegarde et restauration

Base a9f96ce1eb9c588b4b57bbc43f0b67fb801ff3ec. Le 30 décembre, heures locales approximatives. Agents à contexte vierge, modèles et coûts non exposés. Autorisations dans missions.json. Aucun autre auteur produit.

- a1 vers 00h10–24, huit fichiers ci-dessous. Le contrôle de liste ne prouvait pas la restauration. Les nouvelles commandes backup et restore vérifient les données et le catalogue et conservent une référence atomique privée. La mise à jour refuse les sources inconnues et attend la preuve courante.
- i1 et r1 vers 00h24–26, lecture et sorties locales. Candidat 1b39b2cb17a03f070bc34743c34e2a150511f9f071354488e15042c608b6c59e. 17+12 tests réussis, première recette réussie en 27 052 ms. Réserve sur la confusion de la racine d’un volume avec un sous-répertoire installé.
- a2 vers 00h27–29, reprise unique limitée à tools/recovery.py et tools/test_recovery.py. python -B -m unittest discover -s tools -p test_recovery.py -k volume_roots -v a reproduit les deux refus manquants (code 1) puis réussi (0). Temporaire synthétique vide laissé par un premier refus ACL retiré et absence vérifiée.
- i2 et r2 vers 00h29–31, lecture et rapports. Candidat b42d826883c933604dd8cd73e06c0c9f9cc5af0900bc261d471259700e7ea24e. Avis favorable, sous-répertoires refusés pour les deux services et les deux configurations. Aucun affaiblissement constaté. Le coordinateur a vérifié la recette après leur avis favorable au lancement.

## Fichiers et preuves

- tools/recovery.py
- tools/recovery_store.py
- tools/recovery_postgres.py
- tools/deploy_local.py
- tools/test_deploy_local.py
- tools/test_recovery.py
- tools/recovery_drill.py
- docs/guides/deploiement-local.md

Rapports locaux build/iac064/<empreinte>/unit.json, workflow.json, lint.json et links.json. Depuis la racine, Python 3.13.7 sous Windows avec droits nécessaires aux ACL des temporaires privés. Tous les codes suivants valent 0.

- python -B -m unittest discover -s tools -p test_recovery.py — 18 tests en 16,803 s.
- python -B -m unittest discover -s tools -p test_deploy_local.py — 12 tests en 0,220 s. Déploiement simulé, aucun déploiement réel.
- python -B tools/workflow.py --story 064 — ancien format vérifié manuellement. Compilation des scripts et comparaison python -B tools/validation_summary.py --policy errors-v1 --target a9f96ce --reports build/iac064/reference.json build/iac064/candidate.json, 36 et 41 fichiers, 0 erreur et 0 avertissement, pass. git diff --check OK.
- python -B tools/recovery_drill.py — Docker 29.9.2, postgres:17, 27 103 ms. Une exécution fraîche, deux projets, une action, réseau none, aucun port. A vérifiée après redémarrage, B interrompue après dump. Nettoyage via Runtime.remove. A récupérée sans la source. Zéro conteneur et volume iac064 avant et après, aucun marqueur privé dans la sortie.

## Seuils et limites

- NFR: NFR-A-001 NFR-A-004 NFR-E-001 NFR-S-002 NFR-S-004 NFR-S-006 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-C-010 NFR-C-011

A1 A4 E1 — aide python -B tools/recovery.py --help et erreurs CLI utilisables sans souris et textuelles. S2 S4 S6 C10 C11 — diagnostic corrélé, marqueur absent, refus de lecture et suppression depuis TEST, pas de résidu. R1 à R5 — essai concurrent réellement bloqué, reprise sans écrasement, rejeu sur cible neuve, comparaison des identifiants, états, historiques, liens et fichiers sans écart. Tests de corruption, absence et schéma incompatible. Q1 Q6 Q7 Q9 — compilation verte, dépendances à sens unique entre orchestration, PostgreSQL et stockage, responsabilités distinctes et contrats testés, règle commune de racine, sans hiérarchie spéculative (SOLID, DRY, KISS, YAGNI), régression reproduite puis corrigée.

Migrations SQL réelles, registre Flyway et références Git synthétiques. Aucun test de lecture applicative d’un véritable commit Git ni de bascule personnelle. Le catalogue hôte doit rester stable. Copies en clair sous droits privés, administrateur local et opérateur Docker de confiance. Voir guide technique. Renommage en task-001-done.md réservé au coordinateur.
