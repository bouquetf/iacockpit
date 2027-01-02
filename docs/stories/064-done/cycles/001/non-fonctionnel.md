# Stratégie 064

[Référentiel](../../../../specification/exigences-non-fonctionnelles.md) et [critères](../../story.md), tâche 001, reçu puis audit vagues 2, 4 et 6.
- NFR: NFR-A-001 NFR-A-004 NFR-E-001 NFR-S-002 NFR-S-004 NFR-S-006 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-C-010 NFR-C-011

| Obligations | Critères et mesure | Résultat requis |
|---|---|---|
| A1 A4 E1 | 1–4, CLI sur poste, aide et refus au clavier | Erreurs textuelles sans couleur nécessaire |
| S2 S4 S6 C10 C11 | 2–4, sécurité et exécution, marqueur fictif et inventaires avant/après | Action et résultat corrélables, zéro fuite, accès croisé ou résidu |
| R1 R2 R3 R4 R5 | 1–5, robustesse, tentative concurrente, interruption, rejeu, redémarrage | Zéro écrasement ou divergence, diagnostic et reprise possible |
| Q1 Q6 Q7 Q9 | Tous, statique et architecture, compilation et tests | Aucune nouvelle erreur, cycle ou dépendance interdite, revue SOLID DRY KISS YAGNI et régression couverte |

Une exécution par cas, en série sans préchauffage, un écrivain concurrent, deux projets et une action partagée sur iac064 sans port. Environnement de la matrice qualité. Borner les commandes, interrompre si saturation. Durée et espace exploratoires sans seuil produit. Appliquer W1–5 et W7–9 au suivi des preuves. Pas de droits métier, de changement de passerelle, de mutation UI, de promotion CI ni de navigation, autres exigences de ces familles hors périmètre. Aucun nouveau seuil.
