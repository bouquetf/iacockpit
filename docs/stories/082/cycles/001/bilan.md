# Story 082 — Cycle 001 — GO avec réserves

Les trois tests Java qui échouaient faute de Git sur master passent avec la
nouvelle image isolée. Les quatre critères et les vingt exigences sont
couverts selon [l’audit](../../validation/2027-01-02-1258-4406f0e/index.md).
Le runner partagé reste inchangé.

Première tentative sur deux, sans audit antérieur. Les [missions](missions.json)
couvrent 31 min 13 s du début de la réalisation à la réception de l’audit.
Le [résultat](resultat.json) ne donne pas la durée totale du cycle. Une
reprise ciblée, aucune pause, cause répétée ou dépendance bloquante constatée.

## Réalisation

La [tâche 001](task-001.md), seule prévue, est terminée. Le profil courant
ajoute Git et ses dépendances vérifiées à l’image approuvée. Une sonde
écrit et relit un objet Git hors réseau, sans privilèges, avant de démarrer
les tests. La reprise a ajouté le refus anticipé d’une étiquette occupée
et du témoin incompatible sur ce profil. Le profil historique et les preuves
antérieures sont conservés.

## Vérifications et limites

- Candidat local de cinq fichiers CI, empreinte `916fb2783c`, sur
  `story/082-runner-git`, base `4406f0e`. Après reprise, 111 tests Python
  réussis en 82,049 s. La sonde réussit sur l’image courante et refuse le
  témoin sans Git avec le code 42. Les contrôles ont rejeté l’index non signé,
  l’archive altérée et une dérive avant Gradle.
- Essai Docker de 349 s, trois cas Git vérifiés individuellement. Les XML
  ne sont plus disponibles après nettoyage. Aucun résidu de cet essai.
- [Jenkins isolé nº 1](http://127.0.0.1:54127/job/iacockpit-master/1/)
  sur le même master et la même image `sha256:96d838377c99…`. Six étapes
  réussies en 139,751 s cumulées hors attente, 244 tests Java sous JDK 25
  sans omission, 101 web, 268 outils Python, 16 de boucle, 45 navigateur
  et 13 audits sans violation. Aucun commit de livraison de #082 qualifié.
- L’audit a recoupé les [mesures](verification.json) sans relancer les
  services. La construction avec cache précède la reprise du script, à
  recette et image inchangées. Réemploi de #070 pour la concurrence et le
  cloisonnement. Aucun nouvel avertissement signalé. Pas d’acquisition à
  froid, de charge simultanée ni d’inspection IDE. Le détail des diagnostics
  applicatifs par outil et l’isolation effective des agents restent non
  attestés. Aucun dépassement de mandat établi.

## Réserve et décision

Aucune correction obligatoire. La [réserve M01](reserves.md) a donné
lieu à la [tâche 002](../../story/task-002.md), P3 facultative, sans
dépendance, pour fix_outillage et qa_statique. Sur le profil historique,
une étiquette occupée peut provoquer un téléchargement et une construction
inutiles avant le refus. L’image existante reste protégée. Réutiliser le
témoin approuvé et garder un seul opérateur, car le contrôle d’étiquette
n’est pas atomique.

Le [suivi](suivi.md) confirme que les parcours applicatifs restent inchangés.
Le [guide CI](../../../../../ci/README.md) décrit la préparation et le retour.
Aucun guide fonctionnel ni ajout au changelog requis.

Recommandation de publication sur GitHub avec M01 ouverte, PR dédiée
vers master et qualification de sa révision exacte. La collecte en paire
requiert un accord distinct avant le build. Une autre option est de
reprendre localement la tâche 002 pour vérifier le refus avant acquisition
dans les deux profils, ou de différer. Le verdict ne vaut pas autorisation
de publication, de fusion, d’activation partagée ou de déploiement.
