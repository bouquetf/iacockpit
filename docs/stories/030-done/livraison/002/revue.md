# Revue locale de la story 030

Le 23 décembre vers 01 h 30–31, release030 et trace030, contextes indépendants en lecture seule sur story/030-gradle, base bd9d74e et incrément local, modèles non relevés. Douze empreintes conformes et déplacements à contenu constant. Les trois critères et G-1 sont couverts par [l’audit](../../validation/2026-12-23-0127-bd9d74e/index.md). Le [guide](../../../../functional/030.md) précise désormais les commandes Linux avec sh, également pour les exemples du comparateur. Le contrôle du journal a été rejoué. Aucun secret signalé. Exclure les cinq écarts IDE, exports, sorties de build et journaux.

Les copies figées de conception et de qualité conservent les liens relatifs de leur emplacement initial. Consulter [la conception](../../conception.md) et [la grille](../../qualite.md) à la racine de la story. Le bilan 001 vise la [tâche 002 désormais terminée](../../story/task-002-done.md). Les plans et la preuve de ciblage IntelliJ conservent le chemin de travail de l’époque. Ne pas diffuser les preuves locales hors du poste.

Avant intégration, vérifier sur le commit propre le build complet, les deux refus attendus, la comparaison des paquets et le redémarrage Compose. Après intégration, surveiller la prise en compte du SHA par Jenkins. En cas de régression, annuler le changement et reconstruire la version précédente en conservant le volume PostgreSQL.
