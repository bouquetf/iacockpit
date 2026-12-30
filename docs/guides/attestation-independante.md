# Qualifier le service et finaliser une revue indépendante

Le coordinateur organise les contrôles. Un opérateur habilité ou un service indépendant du candidat vérifie les originaux et transmet son verdict par le canal de confiance prévu par le [guide CI](../../ci/README.md). La personne qui décide de la clôture examine ensuite le résultat. Le tableau de bord ne délivre aucune habilitation.

## Préparer une qualification réelle

Conserver le circuit existant pendant la qualification. Les essais synthétiques valident la logique locale de concordance et de reprise. Ils ne démontrent ni la séparation des administrateurs, ni la persistance après perte de l’hôte, ni la rotation réelle des identités.

| Étape | Preuve à réunir | Condition pour poursuivre |
|---|---|---|
| Mandat | Responsable, relecteur, identité dédiée, cible, période, droits, durée de conservation et canal de retour | L’exploitant confirme la séparation du producteur, du vérificateur et du consommateur. La personne habilitée autorise explicitement le périmètre de lecture. |
| Installation isolée | Versions intégrées, inventaire vérifié, horloge, journal durable et restauration testée sur copie | Le candidat ne peut ni modifier le vérificateur ou ses preuves, ni écrire dans le canal de décision. Aucun accès de promotion ou de déploiement. |
| Observation sans émission | Décisions de référence indépendantes et mesures expurgées sur les mêmes tentatives | Après accord de lecture seulement, comparer chaque verdict et son motif. Aucune émission utilisable, opération TEST ou modification du permanent. |
| Évaluation humaine | Inventaire des cas, écarts, limites, révocation, responsable et procédure de repli | Tous les cas requis ont une preuve et aucun écart inexpliqué. Demander explicitement de clore la qualification, corriger ou différer. |
| Activation éventuelle | Identité, révision, empreinte du kit, cible, période, responsable et plan de retour approuvés | Exiger un autre accord explicite avant toute émission. Aucun effet rétroactif sur les anciennes tentatives. |

### Cas à consigner

Pour chaque cas, consigner le périmètre, le résultat de référence, le résultat observé, les références expurgées et l’avis indépendant. Garder les données privées sur l’hôte habilité. Utiliser des copies isolées pour les essais de panne.

- Vérifier une tentative conforme et un refus de référence sur les originaux. Rapprocher le dépôt, l’installation, la PR, le build, les deux SHA complets, les arbres, les rapports, les observations, la chronologie et les paquets.
- Tester une pièce absente ou remplacée, une cible modifiée et un verdict inversé dans chaque sens. Exiger un refus sans consommation. Le reçu doit correspondre aux octets effectivement lus.
- Tester une identité révoquée ou expirée, son renouvellement et le changement de cible. Seule la nouvelle tentative autorisée peut progresser.
- Interrompre la transmission, redémarrer, rejouer deux fois et provoquer deux lectures concurrentes. Vérifier une consommation unique sur le banc. Simuler aussi l’indisponibilité du canal et la restauration d’un ancien registre. Suspendre toute décision incertaine.
- Vérifier que les rapports ne divulguent ni identifiants d’accès, ni secrets, ni journaux privés. En cas d’écart, suspendre l’émission, préserver les originaux, rapprocher les messages incertains et revenir au circuit antérieur validé sous mandat.

## Traiter une PR sans attendre l’activation du service

1. Vérifier les pointes distantes, le build et les originaux. Inviter l’humain à examiner les preuves pendant les contrôles automatiques. Si la seule pièce manquante est le reçu, publier un rapport `NO GO` de phase `review.attestation`. Indiquer la tentative dans le résumé, le SHA source dans `revision`, le SHA cible dans `base` et l’identifiant du dernier événement CI dans `causationId`. Utiliser une référence expurgée et un identifiant de rapport stable.
2. Relayer la question humaine du dashboard. Proposer de vérifier un reçu déjà transmis séparément, de désigner un responsable habilité, de corriger ou de différer. Une simple réponse « A » ne produit pas de reçu. En l’absence de canal habilité, indiquer ce qui manque et qui peut le fournir.
3. L’opérateur indépendant examine les originaux. Il retourne par le canal distinct sa référence d’habilitation, la tentative, le build, la date, la décision et l’empreinte approuvée ou le motif du refus. Ne jamais récupérer cette empreinte depuis la proposition du candidat ni la copier dans le dashboard.
4. Contrôler l’origine, la validité, les deux pointes et la correspondance exacte du reçu. Suivre la procédure `--promotion-only` du guide CI. Tout résultat autre que `Promotion PASS` maintient le blocage. Ne jamais lancer une admission TEST pour ce contrôle.
5. Si toutes les preuves obligatoires sont valides, publier un nouveau rapport de phase `review.finalize`, avec son propre identifiant et la même tentative CI. Présenter les réserves et demander **« Clore uniquement la revue, demander des corrections ou différer ? »**. Enregistrer seulement la réponse réelle liée à la question affichée. Toute demande de fusion reste distincte.
6. Après interruption, consulter les décisions et rapports avant de relancer. Lors d’un changement de cible, enregistrer la nouvelle base et l’état CI actualisé, même si le nom de branche est identique. Toute nouvelle tentative impose une nouvelle vérification. Après chaque fusion, réévaluer les PR restantes sur le nouveau master.
