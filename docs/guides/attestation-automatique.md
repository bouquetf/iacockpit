# Attestation automatique des PR

Le coordinateur lance le client depuis la racine de confiance de l’hôte.
Le code, les paramètres réseau et les certificats du candidat sont exclus.
Le service indépendant reste seul habilité à examiner les preuves et à
délivrer un reçu. Le service d’observation peut alimenter le dossier.
Son mandat de lecture ne permet aucune émission.

## Parcours standard

1. Vérifier le classement sur les deux pointes selon le [guide de livraison](workflow.md#validation-jenkins-avant-fusion).
   Conserver l’exemption documentaire confirmée et les décisions historiques.
   Pour une nouvelle PR exigeant un reçu, exécuter `python -B -m ci.attestation_client`
   avant la qualification. Cette lecture ne demande aucun reçu. Attendre
   `Attestation READY` et le code 0 avant une qualification dédiée.
   Un Jenkins déjà lancé doit toujours être suivi jusqu’au résultat terminal.
2. Sur succès Jenkins vérifié, rapprocher la PR ouverte, la branche source,
   la cible, le job, le build et la tentative du registre de confiance.
   Conserver la revue en parallèle et le contrôle de l’instance locale.
   Sans demander de saisie ni d’accord de lancement, exécuter la commande
   suivante avec le fichier privé du moniteur, le numéro de PR et la tentative.
   Garder le diagnostic expurgé séparé de la preuve privée.

   ```text
   python -B -m ci.evidence --config CONFIG --promotion-only --pr PR ATTEMPT
   ```

3. Le client contrôle les entrées de promotion et les observations avant
   l’envoi. Il vérifie ensuite la revue privée par le contrôle de promotion
   existant, relit le statut du reçu puis vérifie à nouveau les preuves.
   Seuls `Promotion PASS` et le code 0
   ensemble établissent l’éligibilité au moment du contrôle. Revérifier les
   pointes avant décision. Toute autre tentative ou révision exige sa propre
   vérification. La couverture, la finalisation de la revue et la fusion
   restent des décisions distinctes. Aucun lancement TEST ni déploiement.

Après succès, conserver hors Git le fichier privé produit par la commande
`reviews/<tentative>.promotion.txt` sous le nom `promotion.txt` dans le
[dossier de déploiement](deploiement-local.md), avec la revue vérifiée
comme `draft.json`. La sortie expurgée du terminal ne contient pas la preuve
JSON attendue. Ne remplacer aucune archive existante. Si son contenu diffère,
arrêter la reprise et contrôler le dossier de la tentative. Le registre
doit déjà être à la version 7 et correspondre à l’installation. Le dossier
privé de revue doit permettre la publication par lien physique sur le même
volume. Sous POSIX, réserver la lecture et l’écriture au propriétaire.

En cas d’arrêt brutal pendant la publication, deux noms peuvent désigner le
même rapport et bloquer la reprise. L’exploitant suspend les écritures et
vérifie dans le dossier privé l’identité du fichier, les deux noms et le
contenu attendu. Après sauvegarde et identification certaine du temporaire
de cette opération, il peut retirer ce seul nom temporaire. Conserver le
rapport final et rejouer le contrôle. Si un lien est inconnu, maintenir le
blocage et faire examiner l’installation.

## Reprise par le coordinateur

Consigner dans le cockpit la cause, le responsable, la condition de reprise
et les contrôles encore possibles. Publier tout manque obligatoire dans le
même tour. Réutiliser la question déjà ouverte pour cette dépendance.
Poursuivre les autres tâches autorisées.

| Résultat | Action |
| --- | --- |
| `PENDING` | Laisser la demande au service. À la notification de changement ou à la reprise de session, contrôler les pointes puis rejouer automatiquement la même commande. |
| Interruption ou réponse perdue | Réconcilier la tentative en cours avec le registre et réutiliser sa clé. Ne pas relancer Jenkins pour obtenir un nouveau reçu. |
| Service absent, limité à la lecture ou réponse invalide | L’exploitant vérifie l’installation, son habilitation et le canal. Reprendre au précontrôle dès le rétablissement signalé. |
| `DENIED` ou `REVOKED` | Suspendre cette demande jusqu’à résolution explicite du refus par l’autorité indépendante. |
| Preuve incohérente ou `FAIL` | Le coordinateur vérifie les entrées ou fait corriger le contrôle en échec avant une nouvelle qualification si nécessaire. |

Un blocage donne le code 2 et un échec obligatoire le code 1. Si une décision
humaine est indispensable, présenter le dossier bloqué et la seule décision
utile selon le [protocole de revue](../../.agents/skills/iaflow-review/SKILL.md).
Le [circuit manuel](../../ci/README.md#circuit-manuel) exige un choix explicite
et une autorité indépendante vérifiée. Aucune bascule automatique, aucun
contournement d’un refus et aucune émission rétroactive.

## Contrat de l’installation indépendante

L’exploitant provisionne hors dépôt, sous son contrôle exclusif,
`~/.iacockpit-ci/attestation-service/`. Le client utilise `ca.pem` dédié,
`client.pem`, `client.key` lisible sans invite et `installation.sha256`
contenant l’identité de l’installation de promotion en 64 chiffres hexadécimaux
minuscules. Restreindre les droits aux processus de confiance. Le service
écoute en HTTPS avec authentification mutuelle sur `127.0.0.1:9443` avec
cette adresse dans le SAN. Il vérifie l’identité et les droits du client.
Le dépôt ne fournit ni service habilité ni certificat d’exploitation.

- `GET /v1/status` confirme la disponibilité par `READY`.
- `PUT /v1/attestations/{clé}` transmet la liaison JSON comprenant `pr`,
  `installationSha256`, `attempt`, `job`, `build`, `requestedSha`, `targetSha`,
  `testedSha`, `manifestSha256`, `packageSha256` et `contextSha256`.
  La clé et le condensat du contexte suivent [observations.digest](../../ci/observations.py).
  Le service vérifie indépendamment la PR et les pointes, l’installation,
  les preuves et son habilitation. Il garantit durablement une seule demande
  par clé, y compris après interruption. Il dépose les pièces privées selon
  le [contrat de promotion](../../ci/README.md#revue-indépendante).
- `GET` sur la même ressource confirme le même reçu actif après vérification.

Le contrôle de disponibilité dispose de cinq secondes. Les lectures et
demandes de reçu disposent de 120 secondes par opération réseau afin de
laisser le vérificateur contrôler Git et Jenkins. Ce délai ne prolonge ni
la validité de la réponse ni celle du mandat. En cas d’occupation du service
par un autre contrôle, reprendre après la fin de celui-ci.

Chaque réponse HTTP 200 est un objet `application/json` de 8 Kio maximum.
Elle contient exactement `protocol` égal à `iacockpit-attestation-v1`,
`installationSha256`, `nonce` repris de l’en-tête frais `X-Attestation-Nonce`,
`qualified` égal à vrai, `state`, `issuedAtMs` et `expiresAtMs`. Les dates
sont des entiers Unix en millisecondes encadrant l’instant de lecture, fin
exclue, sur cinq minutes au plus. Pour une demande, ajouter `binding`
identique à la liaison. Seul l’état `ACTIVE` ajoute `reviewSha256`, empreinte
hexadécimale minuscule de la revue privée. Les autres états de demande sont
`PENDING`, `DENIED` et `REVOKED`. Ne jamais publier les pièces ou le condensat
privé dans le cockpit.
