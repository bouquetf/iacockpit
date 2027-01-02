# 080 - Reprendre automatiquement une story en attente

En tant que demandeur, je veux que Codex reprenne les travaux autorisés dès
que leurs prérequis sont vérifiés, sans devoir rouvrir chaque conversation.

## Dépendances

Aucune. IAFlow 0.10 fournit le journal du cockpit. Les stories en attente
servent de cas d’usage sans conditionner le développement du coordinateur.

## Critères d’acceptation

- CA1. Un coordinateur local planifié vérifie chaque attente inscrite, y compris
  quand une autre story reste bloquée. Il distingue la dépendance Git, le signal
  externe et la décision humaine.
- CA2. Seule une preuve correspondant à la session, à la story, au cycle, à la
  révision et à l’attente autorise la reprise. Un changement de cible pendant
  la réservation, une session arrêtée ou une décision en cours la bloquent.
- CA3. Le coordinateur réserve durablement la reprise avant de confier le travail
  à un agent. Deux passages ou deux processus ne relancent pas la même tâche.
  Après interruption, une réservation incertaine reste visible.
- CA4. Le coordinateur suit le workflow de la story et restitue le résultat
  ou le blocage. Ni les textes du cockpit ni une reprise ne donnent de droits
  supplémentaires. Aucune soumission CI, publication, fusion ou installation
  par ce mécanisme.
- NFR: NFR-S-001 NFR-S-002 NFR-S-004 NFR-S-006 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005 NFR-Q-001 NFR-Q-006 NFR-Q-009 NFR-C-006 NFR-C-007 NFR-W-001
