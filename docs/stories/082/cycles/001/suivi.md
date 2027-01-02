# Cycle 001 de #082

Base 4406f0edffcdc851df7b02df3bf63981b093ad1e sur story/082-runner-git. Le choix A autorise une réalisation locale, sans publication, activation partagée ni déploiement. Tâche 001, profil fix_outillage, 25 minutes. Contrôles et méthodes figés dans qualite.md, conception.md et non-fonctionnel.md. Réserver les images, ports et réseaux de test à #082. Code et tests en anglais. Le coordinateur exécute la construction isolée et les suites complètes. Aucune modification du travail des autres stories.

## Clôture de la validation

Les originaux figés du cycle sont conservés hors Git. Pour la publication,
la racine locale du plan est remplacée par un point et les liens des copies
sont adaptés à leur emplacement, sans modifier les critères.
Pour la navigation, utiliser la [conception](../../conception.md), la
[matrice](../../qualite.md), les [exigences](../../non-fonctionnel.md) et
la [tâche clôturée](../../story/task-001-done.md). Les cibles directes sont
le [Dockerfile](../../../../../ci/runner/Dockerfile), les
[contraintes CI](../../../../specification/ci-cd-locale.md) et les
[exigences transversales](../../../../specification/exigences-non-fonctionnelles.md).

Le [reçu](task-001.md) et le [relevé](verification.json) distinguent les
tests des commandes locales et la qualification de master. Le générateur de
contrat émet lui aussi un avis déjà observé sur la référence. La vérification
finale des ressources étiquetées pour la tentative Jenkins ne trouve aucun
conteneur, réseau ou volume. Le contrôleur et les agents de la pile isolée
restent disponibles pour consulter les résultats. L’image de diagnostic a
été retirée et l’image qualifiée conservée. Aucun service partagé modifié.

### Documentation

Contrôle story-docs réalisé sur le diff, les critères et les résultats de
l’audit. Le changement concerne uniquement le runner de test et ses
opérateurs. L’application et ses parcours sont inchangés. Aucun guide
fonctionnel ni entrée de changelog à créer. La préparation, les limites et
le retour sont décrits dans le [guide CI](../../../../../ci/README.md).
