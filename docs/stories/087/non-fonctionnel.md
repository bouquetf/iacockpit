# Contrôles de la story 087

Les critères C1 à C4 de la [story](story.md) sont mis en œuvre en deux étapes,
[identité](story/task-001-done.md) et [service](story/task-002-done.md).
Les [preuves de préparation](cycles/001/task-001.md) et les [preuves de service](cycles/001/task-002.md)
séparent essais locaux et habilitation de l’installation.

| Exigence | Contrôle associé |
| --- | --- |
| [NFR-S-002](../../specification/exigences-non-fonctionnelles.md#nfr-s-002) | C4 · Rechercher les secrets dans les sorties et les fichiers suivis. |
| [NFR-S-006](../../specification/exigences-non-fonctionnelles.md#nfr-s-006) | C1–C3 · Exécuter avec des profils jetables et des originaux synthétiques. |
| [NFR-R-005](../../specification/exigences-non-fonctionnelles.md#nfr-r-005) | C1–C3 · Relancer la préparation puis redémarrer le service et retrouver la même liaison. |
| [NFR-Q-001](../../specification/exigences-non-fonctionnelles.md#nfr-q-001) | C4 · Compiler les modules et contrôler les diagnostics obligatoires. |
| [NFR-Q-006](../../specification/exigences-non-fonctionnelles.md#nfr-q-006) | C2–C3 · Examiner SOLID, DRY, KISS et YAGNI dans le diff de chaque tâche. |
| [NFR-Q-009](../../specification/exigences-non-fonctionnelles.md#nfr-q-009) | C1–C4 · Vérifier l’absence du module initial puis les refus et les reprises après réalisation. |
| [NFR-C-006](../../specification/exigences-non-fonctionnelles.md#nfr-c-006) | C3 · Lier le verdict au contexte réel, aux deux SHA, à la PR, au build et à la tentative. |
| [NFR-C-007](../../specification/exigences-non-fonctionnelles.md#nfr-c-007) | C3 · Refuser un original substitué ou révoqué et un mandat non qualifié. |
| [NFR-C-010](../../specification/exigences-non-fonctionnelles.md#nfr-c-010) | C1–C3 · Confronter les préparations concurrentes, vérifier l’unicité persistante et utiliser un port éphémère. |
| [NFR-W-001](../../specification/exigences-non-fonctionnelles.md#nfr-w-001) | C4 · Distinguer vérifications Python et qualification de l’hôte, sans effet UI. |
| [NFR-W-002](../../specification/exigences-non-fonctionnelles.md#nfr-w-002) | C1–C4 · Rapprocher référentiel, deux prompts, empreintes et rapports. |
| [NFR-W-005](../../specification/exigences-non-fonctionnelles.md#nfr-w-005) | C1–C2 · Réutiliser l’identité valide sans répétition des opérations manuelles. |
| [NFR-W-007](../../specification/exigences-non-fonctionnelles.md#nfr-w-007) | C1–C4 · Exécuter chaque suite ciblée et les suites de promotion et d’observations. |
| [NFR-W-008](../../specification/exigences-non-fonctionnelles.md#nfr-w-008) | C1–C3 · Revalider mandat, installation, liaison et originaux avant toute réutilisation. |
