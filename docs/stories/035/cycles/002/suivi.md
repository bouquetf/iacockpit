# Reprise de la story 035

État précédent et modifications locales préservés. Seules les tâches du plan sont autorisées. Aucun engagement de livraison. [Préparation](../../preparation/missions.json).

- [Tâche 002](task-002.md) validée.

- [Tâche 003](task-003.md) validée.

Le premier essai UI01 en révision 6 a confirmé une perte du focus après le refus à 320 px. Après signalement, la reprise retry354 inclut ProjectList.tsx et les contrôles clavier et pointeur distincts. Aucune référence visuelle modifiée.

- [Tâche 004](task-004.md) validée.

## Qualification de story/035 sur 0178e43

La partie de l’objectif commun relative à #028 ne s’applique pas à cet espace. Le premier lancement Chromium de 004 sur iac-profile-8d54d66a69f3 a été refusé après perte du focus. La sonde définitive date de 23 h 08 min 54 s avant son lancement à 23 h 09 min 36 s. Le plan local a été resynchronisé en révision 8 après la dernière retouche du scénario, identique à build/reprise/retry004/after.json. La pile iac-profile-eef096343208 confirme les deux largeurs en 197 s. Les contrôles de préparation incluent le rejeu hors cache de 14 tests ciblés (build/reprise/target.log), les liens des originaux correspondant aux copies immuables, le contrôle du workflow et les résultats des piles isolées. Les preuves et empreintes sont regroupées dans build/reprise/control-index.json et ready.json.

La révision 9 a obtenu start pour le candidat 4ced51396d09a1c3b8152e879de30b969f1db30c78e22c0adcaf86a5bf0651af. exec355 a lancé la suite complète une fois, sans résultat en cache. Le contrôle de migration s’arrête avant les assertions métier. Aucune relance ni publication. Le protocole de qualification 005 ne prévoit pas de modification de ce test.

- [Tâche 005](task-005.md) ouverte.
