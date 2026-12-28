# Tâche 006 · Story 062

[Registre](missions.json) · [Suivi](suivi.md) · Base 0178e43

La liste renvoyait HTTP 200 au premier scénario puis 403 au suivant. Le test crée son propre marqueur de refus en mode exclusif et le retire dans finally, puis exige HTTP 200 avec le projet attendu. Les sondes ciblées confirment qu’un marqueur préexistant est conservé et qu’une assertion interrompue libère le marqueur créé. Les contrôles npm check et lint ont réussi. Les preuves avant et après sont dans build/suite3/006. Aucun changement de contrat API.

- NFR: NFR-E-007 NFR-Q-009

fix_interface fix062c3, qa_navigation rev62c3 et qa_increment inc62c3 confirment la correction ciblée dans web/tests/e2e/Tracking.test.ts. Les deux scénarios passent sur une seule pile à 320 et 1280 px en 31,2 et 31,3 s. Chacun impose un GET 403 après révocation puis 200 sur la liste restaurée. npm.cmd --prefix web run check et npm.cmd --prefix web run lint renvoient 0.

La consigne exige aussi une sortie zéro de la suite Chromium. Le mandat partagé avec 005 se termine à 1 sur deux autres parcours. Conserver la correction et requalifier avec 005 sans répéter la suite sur ce candidat.

[Consigne ouverte](../../story/task-006-done.md)
