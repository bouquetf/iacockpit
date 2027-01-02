# Story #074 — Sauvegarder une instance locale personnalisée

## Description

En tant qu’utilisateur du cockpit, je veux sauvegarder mon instance lorsqu’un autre service occupe le port 8080, puis vérifier sa restauration sans toucher à ce service. Le premier réglage pris en charge est le port hôte `IACOCKPIT_PORT` de [Compose](../../../compose.yaml). Cette extension est indépendante de la livraison standard de [#065](../065/story.md).

## Critères d’acceptation

- [ ] CA1 — Sans réglage, conserver le comportement de [#064](../064-done/story.md) sur 8080. Avec un port local valide explicitement configuré, sauvegarder la même base et le même catalogue, puis vérifier la copie sur une cible vierge. Voir T1 et T2.
- [ ] CA2 — Avant la capture, rapprocher la configuration effective, le port publié sur la boucle locale et l’identité des ressources Compose attendues. Un port seul ou une sonde qui répond ne suffit pas. En cas de port invalide, de configuration inconnue ou de cible ambiguë, expliquer le refus sans révéler de secret, sans repli sur 8080 et sans modifier la dernière copie vérifiée. Voir T1 et T2.
- [ ] CA3 — Conserver l’[isolation de TEST et de Jenkins](../../specification/ci-cd-locale.md). Si la cible change ou disparaît pendant la vérification, refuser de valider la génération. Une reprise avec la bonne configuration doit réussir sans modifier les ressources étrangères. Voir T3.

## Tests automatisés

- T1 — Tester le port par défaut, un port personnalisé, les valeurs vides, non numériques et hors plage, ainsi que les divergences avec Compose.
- T2 — Sur données synthétiques, restaurer et comparer la base et le catalogue avec le port standard puis un port dynamique. Placer un témoin sur un autre port et vérifier qu’il reste intact, y compris si une autre instance répond à la sonde.
- T3 — Simuler une interruption et une substitution de cible, vérifier le refus et la conservation de la copie précédente, puis reprendre. Comparer les inventaires et contrôler les journaux.

## Exigences non fonctionnelles

- NFR: NFR-S-002 NFR-S-004 NFR-S-006 NFR-R-001 NFR-R-004 NFR-R-005 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009
- Appliquer les [décisions transversales](../../specification/exigences-non-fonctionnelles.md) aux diagnostics de T2 et T3, aux essais isolés et à la revue du changement.

## Documentation

Décrire le réglage du port, le retour à la valeur par défaut et la conduite à tenir en cas de refus. Indiquer les paramètres admis et ceux qui nécessitent encore une revue.

### Limites connues de #064 à conserver dans le guide

- Les copies locales sont en clair. Restreindre leur accès et conserver la seconde copie sur un support chiffré de confiance. Les empreintes détectent les altérations accidentelles sans prouver la provenance. Le chiffrement intégré et la gestion des clés restent hors périmètre.
- Garder le catalogue hôte stable pendant la capture. La vérification sur une cible isolée ne réalise pas la bascule de l’instance active.
- Après une création Docker tardive ou une indisponibilité prolongée, vérifier les identifiants avant tout nettoyage. Les mesures sur jeux synthétiques ne garantissent pas la durée de blocage des écritures ni la consommation mémoire sur un historique réel.

## Valeur utilisateur

Je peux conserver mon port local sans interrompre une autre application pour vérifier ma sauvegarde.

## Dépendances

- [#064](../064-done/story.md) fournit la capture et la restauration isolée. Programmer cette extension après son intégration.
