# Vérifications de #082

| Critère | Vérification indispensable | Refus à démontrer | Preuve |
|---|---|---|---|
| CA1 | Construire l’image finale Linux amd64 avec une source de préparation approuvée compatible | Origine non authentifiée, archive altérée ou contrôles de la cible différents | Versions et empreintes des dépendances, identité Docker et résultat de construction |
| CA2 | Sous UID 1000, sans réseau, écrire et relire le même objet dans un dépôt nu temporaire | Binaire absent ou inexécutable | Sortie expurgée et code de retour de la sonde |
| CA3 | Vérifier les trois usages réels du dépôt, la suite Java et les étapes du paquet, navigateur compris | Erreur remontée sans masquer un échec ni ignorer un test | Rapports Java et Jenkins du SHA exact, état des étapes, durée et omissions |
| CA4 | Comparer l’image attendue à `tools.image`, relire le rapport hors ligne et documenter la reprise | Mauvaise empreinte ou preuve manquante | Manifeste, identité du paquet, inventaire final et référence de retour |

La mise au point emploie une pile Docker jetable et des données synthétiques.
Les commandes de préparation approuvées, l’image et le SHA doivent être
consignés avant la réalisation. Les tests de contrat du runner et du courtier
sont rapides. La construction de l’image, Java avec PostgreSQL et la
qualification complète restent à faire sur le correctif.

Le contrôle du poste a reconnu le SDK et JAVA_HOME en version 25. La JVM
effective de Gradle dans l’IDE et les plugins actifs restent à confirmer pour
une inspection IDE. Le poste sélectionne Node 24 par défaut. Utiliser Node
22.20.0 et npm 10.9.3 de l’image pour l’exécution CI. Aucun test de cette
nouvelle story n’est déclaré acquis sur la seule base du diagnostic de #036.
