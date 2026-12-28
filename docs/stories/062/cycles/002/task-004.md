# Tâche 004 · Validée

[Critères et commandes](../../story/task-004-done.md) · [Missions](missions.json)

a624 fix_backend, r624 qa_robustesse et inc624 qa_increment favorables sur révision 6. tools/tracking.py crée la première référence par lien physique exclusif après fermeture du temporaire. tools/test_tracking.py vérifie interruption, collision et deux rejeux après modification du plan. R-001, R-004, R-005 et Q-009 confirmées sur ce périmètre.

build/reprise/004/before-real.log montre une référence tronquée à neuf octets et JSONDecodeError, code 1. retry.log confirme la reprise sans écrasement. after.log et workflow.log, commandes du critère codes 0. Relance indépendante de 15 tests en 1,392 s. Liens physiques nécessaires. Un arrêt brutal peut laisser un temporaire. Aucun rétablissement silencieux si la référence publiée est perdue ou tronquée.

NFR-R-001 NFR-R-004 NFR-R-005 NFR-Q-009
