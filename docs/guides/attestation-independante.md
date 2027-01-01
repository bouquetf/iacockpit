# Qualifier le service et finaliser une revue indépendante

Le coordinateur organise les contrôles. Un opérateur habilité ou un service indépendant du candidat vérifie les originaux et transmet son verdict par le canal de confiance prévu par le [guide CI](../../ci/README.md). La personne qui décide de la clôture examine ensuite le résultat. Le tableau de bord ne délivre aucune habilitation.

## Préparer une qualification réelle

### Banc de collecte et lecture indépendante

Sur l’installation de confiance, employer le lecteur intégré compatible avec le format de la cible. Un ancien canevas sans `observations`, `timestampMs` ou `installationSha256` ne permet pas de préparer l’essai. Régénérer le canevas avec les originaux et un lecteur compatible dans une copie distincte. Ne jamais compléter des mesures passées par déduction.

1. Obtenir le mandat et réserver un banc neuf. Désigner les deux références publiées et autorisées avec leur SHA et le SHA de master. Synchroniser les trois références sur le clone dédié et vérifier les pointes distantes. Préparer une source d’événements indépendante avant admission. L’observateur permanent et la référence master ne servent pas de témoin.
2. Construire `ci.observation_host.ReadRegistry(config, query_client)` avec un client de consultation fourni par l’hôte. Le registre v7 s’ouvre en lecture seule, sans création ni migration. Exécuter `check_batch(registry, target, candidate, witness, baseline)`. Les branches sont des couples (référence complète, SHA). Le dernier argument est le canevas de compatibilité du lecteur, jamais une preuve du futur build. Ce contrôle vérifie les pointes locales, le format et le registre vide. Il ne valide ni les droits ni l’état des sondes.
3. Démarrer `ci.observation_host.observe_batch(registry, target, candidate, witness, baseline, events)` avant les admissions. Cette fonction inclut le précontrôle précédent. La fonction de confiance `events()` doit établir la surveillance de l’hôte et du moteur, puis signaler sa disponibilité à l’opérateur. Seules les deux tentatives prévues sont admises. Utiliser une horloge Unix commune en millisecondes. Alimenter le flux avec les données originales ci-dessous et interrompre l’essai dès la première saturation, perte de visibilité ou sortie du mandat.

| Événement | Origine |
|---|---|
| interval | `agent_interval(row, build, console)` lit les marqueurs uniques de début et fin de l’agent. |
| sample | `sample_events(owner, attempts)` interroge uniquement les conteneurs du propriétaire et des deux tentatives. Répéter pour chaque rôle, au moins deux points par conteneur. |
| isolation | La sonde indépendante du banc fournit les quatre résultats de lecture des témoins privés au même instant pour chaque rôle. Ne pas déduire un refus de l’absence de réponse. |
| monitor | Les deux superviseurs indépendants fournissent les fenêtres contiguës, leur complétude et les saturations observées, depuis avant les admissions jusqu’à la fin des deux exécutions. |

4. Le collecteur rapproche les deux dossiers Jenkins, les pointes et l’installation. L’exploitant conserve les originaux et dépose séparément le bloc validé conformément au [guide CI](../../ci/README.md#relevés-de-concurrence-et-de-saturation). Les compteurs de nettoyage et de confidentialité, les diagnostics comparés et les vérifications manuelles applicables restent distincts.
5. Sur l’hôte indépendant, construire `HostAuthority(resolve_live, exports, config)`. Le résolveur authentifié de l’hôte retourne le mandat actif et révocable lié aux pointes en direct. Le répertoire privé en lecture seule contient l’export indépendant nommé par tentative, hors du clone et du registre. Interdire tout accès en écriture au candidat, au producteur et au coordinateur. Ne jamais construire ce résolveur à partir des entrées de la PR. `observe(request, registry, authority)` retourne un diagnostic et ne signe aucun reçu.

Les services d’identité, les sondes d’isolation et de saturation de l’hôte et le canal de remise doivent être fournis et habilités indépendamment. Les tests hors ligne couvrent le protocole. Ils ne constituent pas une habilitation. Sans ces services, conserver le blocage explicite et ne pas consommer un nouveau build.

Conserver le circuit existant pendant la qualification. Les essais synthétiques valident la logique locale de concordance et de reprise. Ils ne démontrent ni la séparation des administrateurs, ni la persistance après perte de l’hôte, ni la rotation réelle des identités.

| Étape | Preuve à réunir | Condition pour poursuivre |
|---|---|---|
| Mandat | Responsable, relecteur, identité dédiée, cible, période, droits, durée de conservation et canal de retour | L’exploitant confirme la séparation du producteur, du vérificateur et du consommateur. La personne habilitée autorise explicitement le périmètre de lecture. |
| Installation isolée | Versions intégrées, inventaire vérifié, horloge, journal durable et restauration testée sur copie | Le candidat ne peut ni modifier le vérificateur ou ses preuves, ni écrire dans le canal de décision. Aucun accès de promotion ou de déploiement. |
| Observation sans émission | Décisions de référence indépendantes et mesures expurgées sur les mêmes tentatives | Après accord de lecture seulement, comparer chaque verdict et son motif. Aucune émission utilisable, opération TEST ou modification du permanent. |
| Évaluation humaine | Inventaire des cas, écarts, limites, révocation, responsable et procédure de repli | Tous les cas requis ont une preuve et aucun écart inexpliqué. Demander explicitement de clore la qualification, corriger ou différer. |
| Activation éventuelle | Identité, révision, empreinte du kit, cible, période, responsable et plan de retour approuvés | Exiger un autre accord explicite avant toute émission. Aucun effet rétroactif sur les anciennes tentatives. |

### Rejeu Docker facultatif des deux tentatives

Sur le banc de confiance uniquement, `ci.docker_observation.observe_pair` permet de vérifier les deux dossiers en une seule collecte. Sans argument `image`, la fonction retourne `None` avant tout accès au registre, à Jenkins ou à Docker. Les appels existants à `observe_batch` conservent leur comportement. Ne pas exécuter les deux collecteurs sur le même lot.

```python
from ci.docker_observation import observe_pair

documents = observe_pair(
    config, target, candidate, witness, baseline, events, counters,
    image=trusted_local_image_id,
)
```

L’hôte fournit la configuration de la copie isolée et les paramètres du banc décrits plus haut. Choisir hors de la PR une image Python approuvée déjà présente localement, par son identifiant immuable `sha256:` suivi des 64 chiffres hexadécimaux. Le conteneur doit pouvoir exécuter Python 3.13 et lire le montage temporaire avec l’identité 31073. Le précontrôle démarre ce lecteur avant l’ouverture de `events()`. Aucune admission Jenkins n’est déclenchée par le raccordement. Attendre la confirmation des sondes indépendantes avant de soumettre les deux jobs prévus.

Après la fin des deux jobs et les contrôles de nettoyage et de confidentialité, `counters()` retourne un dictionnaire indexé par les deux identifiants de tentative. Chaque valeur contient exactement trois entiers positifs ou nuls.

- `detectionMs` mesure le délai entre la modification de la référence et sa détection.
- `residualResources` dénombre les ressources du lot encore présentes après nettoyage.
- `leakedMarkers` dénombre les fuites détectées dans les journaux et rapports.

Fournir uniquement les mesures réellement observées. Les quatre autres compteurs sont recalculés à partir des événements. Le lecteur reçoit les contextes techniques et les observations sur son entrée standard. Il ne reçoit ni jeton Jenkins, ni base du registre, ni accès réseau. Une image indisponible, une preuve incomplète, une incohérence au rejeu ou un changement du registre, des pointes locales ou de l’installation entraîne une exception. Bloquer le lot et conserver le motif sur l’hôte. Ne jamais retenter automatiquement une admission.

En cas de succès, conserver les deux documents privés par tentative. Chacun contient `observations` et `measurements`. Le rejeu sur un moteur administré en commun ne démontre pas l’indépendance administrative. Il ne délivre aucun reçu et ne remplace ni les contrôles manuels ni la vérification des pointes distantes, du mandat et de sa révocation. Pour revenir au fonctionnement antérieur, retirer cet appel avant le prochain lot. Ne pas réutiliser les mesures d’une tentative passée.

Tests hors ligne avec `python -B -m unittest ci.test_docker_observation ci.test_host_collection ci.test_observation_host ci.test_observations`.

### Cas à consigner

Pour chaque cas, consigner le périmètre, le résultat de référence, le résultat observé, les références expurgées et l’avis indépendant. Garder les données privées sur l’hôte habilité. Utiliser des copies isolées pour les essais de panne.

- Vérifier une tentative conforme et un refus de référence sur les originaux. Rapprocher le dépôt, l’installation, la PR, le build, les deux SHA complets, les arbres, les rapports, les observations, la chronologie et les paquets.
- Tester une pièce absente ou remplacée, une cible modifiée et un verdict inversé dans chaque sens. Exiger un refus sans consommation. Le reçu doit correspondre aux octets effectivement lus.
- Tester une identité révoquée ou expirée, son renouvellement et le changement de cible. Seule la nouvelle tentative autorisée peut progresser.
- Interrompre la transmission, redémarrer, rejouer deux fois et provoquer deux lectures concurrentes. Vérifier une consommation unique sur le banc. Simuler aussi l’indisponibilité du canal et la restauration d’un ancien registre. Suspendre toute décision incertaine.
- Vérifier que les rapports ne divulguent ni identifiants d’accès, ni secrets, ni journaux privés. En cas d’écart, suspendre l’émission, préserver les originaux, rapprocher les messages incertains et revenir au circuit antérieur validé sous mandat.

## Précontrôler le lecteur et vérifier une tentative en observation

Sur l’hôte indépendant, le processus de confiance appelle [ci.attestation](../../ci/attestation.py) depuis sa version intégrée. Seule la demande peut provenir du coordinateur. Le processus fournit lui-même les deux adaptateurs en lecture seule. Ne jamais charger du code, un mandat, des chemins de fichiers ou des identifiants d’accès fournis par la PR.

```python
from ci.attestation import preflight, verify

request = dict(repository="iacockpit", pr=pr_number, attempt=attempt_id,
               job="iacockpit-branches", build=build_number,
               source=head_sha, target=base_sha, installationSha256=installation_id)
availability = preflight(request, authority)
if availability["status"] == "READY":
    observation = verify(request, authority, registry)
```

Utiliser des numéros entiers positifs, l’identifiant de tentative sur 32 caractères hexadécimaux, les deux SHA Git complets et l’empreinte d’installation sur 64 caractères hexadécimaux, en minuscules. Le précontrôle ne lit aucune archive. Seul `READY` indique qu’un lecteur est disponible pour ce périmètre. Une absence de réponse ou tout autre statut maintient le blocage.

- `authority.current()` interroge le canal authentifié de l’exploitant. Il renvoie le `Mandate` actif de l’identité connectée ou `None` si la vérification est impossible. Il doit contrôler la révocation, la disponibilité du canal, le rattachement de la PR au dépôt et les pointes distantes à chaque appel. Le champ `scope` est un `Request` obtenu indépendamment. Le mandat porte une référence unique, le type `operator` ou `service`, trois identités canoniques distinctes, le canal, la fenêtre en secondes Unix (fin exclue) et le droit exclusif de lecture. Utiliser des alias techniques minuscules. La vérification réinterroge l’autorité avant de rendre son résultat.
- `authority.original(mandate)` fournit les octets exacts de l’export JSON indépendant (4 Mio maximum). Le lecteur habilité doit avoir contrôlé les rapports bruts, la couverture, les vérifications manuelles et la fidélité de la normalisation. Si un original manque, refuser la lecture. Ne jamais renvoyer la proposition du candidat ni lire pour cette source le fichier de revue à comparer.
- `registry` expose la configuration CI de confiance, les transactions de lecture `transaction(False)` et le client Jenkins de consultation (`url`, `query`). Sur l’hôte isolé, présenter en lecture seule le clone CI à jour et le registre déjà initialisé aux mêmes chemins absolus résolus que sur l’installation d’origine. Conserver le chemin du dépôt, celui de `admissions.sqlite3`, le contenu de `builds/owner`, l’origine Git configurée, l’alias et le port. Un autre chemin de clone ou de registre change l’empreinte et entraîne `BLOCKED`, même à contenu identique. Si ces chemins ne peuvent pas être conservés, suspendre la vérification sans réécrire les preuves. Le contrôle réutilise les vérifications CI des archives, arbres, paquets et résultats Jenkins. Il rapproche ensuite la revue de l’export indépendant octet par octet, rejoue les observations de l’hôte et recontrôle la tentative et les pointes locales. Il ne synchronise pas le dépôt.

`MATCH` indique une concordance technique. `FAIL` signale un contrôle défavorable. `BLOCKED` impose de vérifier le mandat, la tentative ou les originaux selon le champ `reason`. Conserver ces résultats dans le dossier d’observation. Aucun de ces retours ne contient de reçu ou d’empreinte approuvée. Le circuit de remise et la décision humaine ci-dessous restent obligatoires.

Le module ne fournit ni authentification de l’exploitant, ni qualification physique de l’isolement, ni canal d’émission. Sans adaptateurs indépendants qualifiés, conserver le circuit opérateur. Pour exercer le contrat sur doubles hors ligne, exécuter `python -B -m unittest ci.test_attestation ci.test_observations` depuis la racine.

## Traiter une PR sans attendre l’activation du service

1. Vérifier les pointes distantes, le build et les originaux. Inviter l’humain à examiner les preuves pendant les contrôles automatiques. Si la seule pièce manquante est le reçu, publier un rapport `NO GO` de phase `review.attestation`. Indiquer la tentative dans le résumé, le SHA source dans `revision`, le SHA cible dans `base` et l’identifiant du dernier événement CI dans `causationId`. Utiliser une référence expurgée et un identifiant de rapport stable.
2. Relayer la question humaine du dashboard. Proposer de vérifier un reçu déjà transmis séparément, de désigner un responsable habilité, de corriger ou de différer. Une simple réponse « A » ne produit pas de reçu. En l’absence de canal habilité, indiquer ce qui manque et qui peut le fournir.
3. L’opérateur indépendant examine les originaux. Il retourne par le canal distinct sa référence d’habilitation, la tentative, le build, la date, la décision et l’empreinte approuvée ou le motif du refus. Ne jamais récupérer cette empreinte depuis la proposition du candidat ni la copier dans le dashboard.
4. Contrôler l’origine, la validité, les deux pointes et la correspondance exacte du reçu. Suivre la procédure `--promotion-only` du guide CI. Tout résultat autre que `Promotion PASS` maintient le blocage. Ne jamais lancer une admission TEST pour ce contrôle.
5. Si toutes les preuves obligatoires sont valides, publier un nouveau rapport de phase `review.finalize`, avec son propre identifiant et la même tentative CI. Présenter les réserves et demander **« Clore uniquement la revue, demander des corrections ou différer ? »**. Enregistrer seulement la réponse réelle liée à la question affichée. Toute demande de fusion reste distincte.
6. Après interruption, consulter les décisions et rapports avant de relancer. Lors d’un changement de cible, enregistrer la nouvelle base et l’état CI actualisé, même si le nom de branche est identique. Toute nouvelle tentative impose une nouvelle vérification. Après chaque fusion, réévaluer les PR restantes sur le nouveau master.
