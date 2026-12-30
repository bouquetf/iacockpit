# 001 — Rejouer les mesures de promotion (P0)

- Dépend de : aucune
- Responsable : story_realisation
- Relecture : story_relecture
- NFR: NFR-C-002 NFR-C-003 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011 NFR-S-002 NFR-S-004 NFR-S-006 NFR-R-004 NFR-Q-001 NFR-Q-006 NFR-Q-009 NFR-W-001 NFR-W-002 NFR-W-003 NFR-W-004 NFR-W-005 NFR-W-007 NFR-W-008 NFR-W-009

Lire AGENTS.md, CONTRIBUTING.md, la [story](../story.md), la [conception](../conception.md), la [matrice](../qualite.md) et les [seuils](../non-fonctionnel.md). JDK 25, code, tests et commentaires en anglais. Documentation en français. Aucune écriture Git même temporaire. Aucun réseau, service, secret, accès aux autres espaces ou attestation réelle.

Réaliser CA1 à CA4. Créer le contrat versionné et le rejeu hors ligne dans ci/observations.py. Intégrer le gabarit, la comparaison et la décision, mutualiser les seuils avec la sonde, adapter les fixtures sans affaiblir leurs assertions. Vérifier le lecteur de promotion exportée dans tools/deploy_local.py sans modifier les opérations. Conserver la compatibilité des lecteurs historiques sans autoriser une nouvelle promotion incomplète. Documenter format, collecte, limites et reprise dans ci/README.md.

Exécuter python -B -m unittest ci.test_observations sur doubles synthétiques uniquement, avec décision valide et refus, y compris substitutions, types, simultanéité, seuils et confidentialité. Couvrir le lecteur exporté par tests simulés. Compiler en mémoire, vérifier les liens et le diff. Aucune erreur nouvelle. Livrer commandes, résultats et limites à la revue indépendante et à story-docs. Aucun renommage par l’auteur.
