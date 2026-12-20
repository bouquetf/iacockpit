# Story #004 : Reporter et réordonner une échéance

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux reporter ou réordonner une échéance identifiable afin d’actualiser mon planning sans perdre la précision du créneau ni son historique.

## Critères d'acceptation

- [ ] Un report clôt l’occurrence source avec le motif « reportée », crée ou retrouve une seule occurrence ouverte à la cible et relie les deux ; l’identité de l’action reste stable.
- [ ] La date locale, le fuseau `Europe/Paris` et la précision d’origine sont conservés ; un créneau souple comme « soir » ne devient pas une heure inventée.
- [ ] Les contraintes « après » et « en dernier » sont conservées séparément de l’heure ; l’attribution d’un nouveau dernier rang le libère pour l’élément précédent sans déplacer les autres créneaux.
- [ ] « Aujourd’hui » et « demain » sont résolus au moment de la demande, pas à partir de la date de vue ; une contradiction entre date et jour provoque une demande de clarification avant écriture.
- [ ] Une commande groupée permet de corriger un item identifié sans modifier les décisions déjà confirmées sur les autres items.
- [ ] La passerelle vérifie les droits et la révision attendue ; le journal garde motif, valeurs avant/après et liens. Un rejeu identique retourne le résultat initial sans doublon.
- [ ] Une issue externe ou locale incertaine est vérifiée avant nouvelle tentative ; le résultat reste « à vérifier » tant qu’il n’est pas confirmé.

## Tests automatisés

- Test unitaire : résolution date/fuseau, précision souple, corrections successives et règles de rang.
- Test d’intégration : report transactionnel, conflit de révision et déduplication d’une commande rejouée.
- Test E2E : reporter deux échéances à demain soir, corriger la seconde et vérifier les deux vues et leurs historiques.

## Documentation

- Décrire la sémantique des occurrences, les précisions temporelles et la clarification d’une date contradictoire.
- Référence : [spécification du cockpit](../../specification/specification.md), « Report, ordre et temps » ; [architecture de référence](../../reference/specification-cockpit-local.md), UC-04 et scénario détaillé de report.

## Valeur utilisateur

Les reports restent traçables et exacts, y compris lorsqu’ils sont groupés, corrigés ou rejoués après une interruption.

## Dépendances

- Story #001 — actions et identifiants stables.
- Story #002 — vues à actualiser après report.