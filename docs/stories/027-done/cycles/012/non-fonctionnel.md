# Protocole #027

Appliquer les [décisions du 27 décembre 2026](../../../../specification/exigences-non-fonctionnelles.md) à la prochaine qualification. Les anciens cycles conservent leurs résultats. Le [plan de reprise](../../story/task-003-done.md) remplace la recette manuelle du cycle 003. Les numéros C1 à C7 de la story désignent ses critères locaux, distincts des identifiants NFR-C.

## Contrôles sur le même candidat

- N1 — Sécurité, intégrité, reprise (S, R, C6 à C8, C10 et C11). Vérifier identités, droits, substitution, interruption, rejeu, absence de faux succès, secrets, accès croisés et résidus. Relire les rapports après nettoyage. Les largeurs 80 et 120 colonnes sont recommandées.
- N2 — Qualité (Q1, Q6, Q7, Q9 et S7). Vérifier quatre refus distincts pour cycle, dépendance interdite, contournement de la passerelle et erreur nouvelle à la combinaison. Vérifier le déplacement seul. Les avertissements et l’absence d’export IDE ne bloquent plus. Joindre la revue SOLID, DRY, KISS et YAGNI et les tests de non-régression.
- N3 — Parcours et accessibilité (A et E applicables). Voir ci-dessous.
- N4 — Trois demandes sur deux branches avec reprise. Une exécution active par branche et deux au total maximum. Publier les mesures. Les 60 secondes de détection, les 30 minutes cumulées et les budgets de 4 CPU, 8 Gio de mémoire et 10 Gio temporaires sont recommandés. Garder les protections d’exécution et arrêter à saturation.

Une installation jetable isolée avec données synthétiques suffit par scénario. Conserver les rapports expurgés, commandes, versions et empreintes. Appliquer les décisions W au découpage, aux preuves et au verdict. Une preuve automatique suffisante dispense de reprise manuelle. Le canal de confiance peut automatiser le contrôle des preuves avant promotion en test. L’accord humain avant fusion reste requis.

## Portée de la revue UI

Playwright et axe sur le paquet isolé, tous les parcours requis réussis, aucune violation nouvelle. Examiner les résultats incomplets. Sur ordinateur, tester au clavier les reprises modifiées de ProjectEditor, les noms accessibles, le message d’erreur indépendant de la couleur, le maintien du brouillon, l’attente sans double envoi, le focus visible et le contraste du texte normal de Save Project dès la réactivation (au moins 4,5 pour 1). Vérifier les traces et mesures du paquet.

Le zoom à 200 % et la largeur de 320 pixels sont recommandés. Les tests existants restent utiles. Aucune attestation vocale, manipulation au lecteur d’écran ni certification globale WCAG n’est demandée.
