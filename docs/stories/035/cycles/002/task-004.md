# Tâche 004 · Validée

[Critères et commandes](../../story/task-004-done.md) · [Missions](missions.json)

a354 fix_accessibilite et r354 qa_accessibilite ont identifié un défaut réel à 320 px et des clics interrompant le parcours. build/reprise/004/integration.log code 1 après 189 s. Reprise retry354 autorisée sur ProjectList.tsx et profile-restart.mjs. check354 et verify354 favorables sur révision 8, sonde finale a48acd43 avant lancement. Retour à Create Project après refus et Project Name après création sans voler le focus déplacé.

build/reprise/retry004/codes.log, syntaxe Node, check, lint et Vitest Profile 2/2 (après EPERM) réussis. Sonde de profils code 0 en 197 s, integration.log. Clavier, pointeur distinct, refus simulés, conservation du choix, confirmation, attente avec envoi unique et reprise réelle aux deux largeurs. Zéro violation axe dans main, minimum mesuré 4,55 pour 1. Seule la description vide ne donne pas de mesure dans les états d’édition et de refus. Essais complémentaires contrast.log puis filled.log avec valeur, couleur calculée noire sur blanc, 21 pour 1 aux deux largeurs. Axe reste indéterminé sur le fond partiellement masqué, sans violation signalée.

La variante privée de web/scripts/validate-ui.ps1 dans build/reprise/ui.ps1 ajoute seulement le réseau réservé. powershell.exe -NoProfile -File build/reprise/ui.ps1 code 0, build/reprise/ui.log 46/46 en 51,4 s, HTML build/validation/iac-ui-97dce78539ee/html/index.html. Piles retirées. Workflow code 0 avec contrôle manuel NFR. Test lecteur d’écran non effectué.

NFR-A-001 NFR-A-002 NFR-A-003 NFR-A-004 NFR-A-005 NFR-A-011 NFR-E-001 NFR-E-005 NFR-E-006 NFR-E-007 NFR-R-004
