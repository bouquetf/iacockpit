# Cycle 016

## Caractérisation 064

Décision utilisateur reçue avant modification fonctionnelle. Refuser les nouveaux noms blancs, identifier les projets existants dont le nom est blanc par leur UUID dans la liste et demander de les renommer avant enregistrement. Aucun renommage automatique ni modification de l’API. Les espaces internes restent inchangés.

space16 a introduit quatre cas dans les composants et Chromium, sans changement produit. Dans build/validation/ui016.log, 33/36 réussites et trois échecs de comparaison des fractions de seconde des dates techniques. Rapport iac-ui-ef227157ffa1. Le serveur refuse une espace ASCII (400), accepte U+00A0, Alpha et Alpha avec espace insécable interne suivi de Beta (201). Les noms sont conservés. rev64 relève l’import relatif. Reprise ciblée retry64, import raccourci et comparaison d’un ajout unique par données métier. Nouvelle mesure avant modification produit avec measure16. Arbitrage demandé sur U+00A0.

## Extension du décompte

Précision après lecture des règles dans ide016/markdown.json. Parmi les 140 alertes de web/src/generated/docs, 90 concernent README.md, 30 une ancre et 20 les bordures de tableaux. Seules 120 concernent donc les liens. Les 24 alertes de cycles antérieurs visent les anciens noms de tâches. Ne pas réécrire ces bilans.

Les 406 alertes du périmètre de comparaison historique ne couvrent pas les Markdown. Le contrôle complémentaire du XML par chemin (ide016/other.json) ajoute 140 avertissements de liens dans web/src/generated/docs et 24 dans docs/stories/001/cycles, soit 570 en tout sur ce périmètre élargi. Dans le reste du projet, web/playwright-report contient 3331 avertissements, 943 faibles et une erreur. Les deux copies des compétences totalisent 10 avertissements, 34 faibles et deux erreurs. Restent quatre avertissements dans openapitools.json et trois faibles dans docs/workflow-dev.html. Aucun retrait. Le diagnostic à la volée ide016/targeted.json confirme les variables sans environnement sur 007 et 043. ProjectResourceTest et AuditLog y sont vierges malgré les diagnostics de lot. Les alertes Java et HTTP de 014 sont strictement identiques par chemin, ligne, règle, sévérité et message.

046 clôturée. 063 corrigée après export, 064 en phase de caractérisation sur données jetables. Aucun accès aux données de production pendant le cycle.

Branche story/001-projets-actions à a9341fc, base master 494158b. Conserver les changements locaux, notamment .idea/jpa.xml et db-forest-config.xml déjà indexés et le profil utilisateur. [Dernier audit](../../validation/20261221-203008-a9341fc/index.md). Nouvel export Project Default dans build/validation/ide016/export, 48 XML. Les fichiers de la comparaison ne sont pas postérieurs à l’export. Le script compare.py reprend la méthode de 014. Les données onTheFly y sont historiques. Contrôles JPA frais dans jpa-after-refresh.json. Aucun rejeu sur une base utilisateur.

Le profil entier relève 3 erreurs, 3 915 avertissements et 980 faibles, hors diagnostics linguistiques. Les erreurs sont dans les deux copies de talk-deck/templates/theme.css et web/playwright-report/index.html. Sur le périmètre comparé de la story, 406 avertissements contre 438 en 014, aucune erreur ni alerte faible. Les 33 alertes du client ont disparu. Une nouvelle alerte vise la propriété generateIdempotencyKey du double de test de 063. Restent 264 variables HTTP et 141 avertissements Java.
