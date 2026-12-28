# Story 035, audit UI du 28 décembre 2026 à 00 h 22 — GO

La migration depuis 1.3.0 atteint 1.5.0 en deux étapes et les mutations héritées passent. B03 est levé. Aucun constat ouvert. La décision porte sur le candidat local, sans autorisation de publication.

## Cible et indépendance

[Story](../../story.md) complète, [conception](../../conception.md), [qualité](../../qualite.md), [protocole](../../non-fonctionnel.md), [plan](../../cycles/003/plan.json), [registre](../../cycles/003/missions.json) et [suivi](../../cycles/003/suivi.md). Racine ., story/035, référence et HEAD 0178e4379410b3e75679900dbd180ee581db6d3c. Aucune modification indexée, 28 fichiers suivis en diff (+359 −13), 20 nouveaux fichiers applicatifs et suivi local de la story. Git signale aussi des conversions LF/CRLF du client. git diff --check retourne 0.

Les 48 SHA-256 de fichiers dans build/inputs-10.json concordent sur disque. Les 47 fichiers de build/reprise/ready.json sont identiques, seul UpgradedMutationTest.java complète la liste. La suite UI reste applicable. Réservation build/suite3/full/reservation.json révision 11, candidat 74cbcac967a3d7d262d7c0d38a20f9825eaac639edeeab4b5c2e6035cb8b3181, empreinte applicative c06bcea25856439ba49a1a87272a232cbabd7bdc71cb6720397d91ded5b10528. Les documents postérieurs nécessitent une actualisation du suivi avant livraison.

Mission storyvalidation035 indépendante de la réalisation. Mandat sans sous-délégation. Passes locales des vagues 1 à 4 et 6 sur preuves existantes, sans nouvelle exécution des suites. Périmètre, métier, régression, conception, robustesse, sécurité, performance, navigation, accessibilité, couverture, diagnostics, exécution, NFR et synthèse locale ne valent pas autant de relectures indépendantes. Vague 5 exclue en audit. Les reçus [001](../../cycles/003/task-001.md), [005](../../cycles/003/task-005.md) et [006](../../cycles/003/task-006.md) documentent les relectures et exécutions du cycle.

Avis qa_trace transmis au coordinateur et à l’auditeur, favorable pour 005 et 006 sur les XML, les empreintes, les migrations et les quatre comparaisons. Les 46 scénarios sont réutilisés du cycle 002. Avis qa_governance sans violation constatée. La reprise est documentée et le seul nouveau chemin produit depuis initial.txt correspond au mandat fix035. Limites du registre initial sans empreinte des fichiers déjà modifiés et coût inconnu. Le coordinateur assure le détail des horaires et le rattachement de la relecture cumulative read35c3 de 001 au mandat de qualification 005.

## Critères et couverture

[Spécification](../../../../specification/specification.md), [référence](../../../../reference/specification-cockpit-local.md) et [exigences transversales](../../../../specification/exigences-non-fonctionnelles.md). Numérotation selon la story. Rapprochement manuel avec les tâches pour cette story sans liste NFR structurée.

| Critère et tâches | Attendu et risque | Résultat observé et preuve |
|---|---|---|
| C1 · 001–004, 006 | Choisir le profil à la création ou reprise, conserver les rôles et éviter une dérive de version | profile-restart.mjs crée puis change de SHA et relit le second après recréation sans catalogue. Projet historique préservé. ProjectProfile conserve les agents et la revue |
| C2 · 001, 003 | Refuser un manifeste incomplet et filtrer les versions par projet | ProfileTest, ProfileManifest et profile.schema.json vérifient les deux agents distincts, capacités, entrées, sorties, ressources, skills, modèles et harnais. Deux versions visibles, portée étrangère exclue dans la sonde |
| C3 · 001, 002, 004 | Avertir sans exécution, obtenir un choix explicite | ProjectResourceTest refuse la version invalide en 400. La sonde contrôle l’absence d’appel indu et le blocage de la sauvegarde jusqu’à confirmation |

| NFR, en complément de 001 | Critère, tâches et risque | Résultat et preuve |
|---|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 NFR-E-001 NFR-E-007 | C1 C3 · 004 · clavier, ordre, noms et automatisation | Chromium, rôles, focus visible et parcours Playwright détaillés ci-dessous |
| NFR-A-004 NFR-A-005 NFR-A-011 | C3 · 004 · erreur intelligible, contraste et axe | Alerte textuelle sur le profil, minimum 4,55 pour 1 et zéro violation, analyse ciblée ci-dessous |
| NFR-E-005 NFR-E-006 NFR-R-004 | C3 · 004 · éviter doublon et perte du brouillon | refuse dans profile-restart.mjs retarde la réponse, compte un envoi malgré Entrée répétée et contrôle attente, reprise et saisie |
| NFR-S-001 NFR-S-003 NFR-S-007 | C1 C3 · 002 003 · isolation de deux projets et passerelle | ProjectService.profiles vérifie la collection et le projet. ProjectResourceTest et GatewayBoundaryTest passent, tiers refusé en 404 |
| NFR-S-002 NFR-S-004 NFR-S-006 | C1 C3 · 002 003 · confidentialité et audit | Marqueur privé absent des réponses et journaux, un audit après rejeu. integration.log confirme les vérifications et le retrait de la pile synthétique |
| NFR-R-001 NFR-R-005 | C1 C2 · 003 006 · persistance après interruption | integration.log lignes 374–378, historique 1.4.0 puis 1.5.0, base neuve 1.0.0 à 1.5.0, relecture après redémarrage |
| NFR-R-002 NFR-R-003 | C3 · 002 006 · rejeu unique et conflit | workflowSelectionUsesProjectPermissionsAndAtomicReplay, FreshMutationTest et UpgradedMutationTest, aucun doublon et rejet 412 |
| NFR-Q-001 NFR-Q-007 | C1–C3 · 005 · erreurs et frontières | Quatre comparaisons favorables, verifyModules et ProjectActionsBoundaryTest réussis |
| NFR-Q-006 NFR-Q-009 | C1–C3 · 002–006 · conception et régression | Relectures des incréments, revue ci-dessous et 21 XML sans omission |

Aucun changement du pipeline ni des workers, familles C et W exclues. Les profils décrivent des rôles sans lancer de traitement.

## Revue de conception et diagnostics

SOLID et DRY. GitProfiles borne les lectures, ProfileManifest valide le schéma local, ProfileCatalog injecté applique la portée. Le contrat ProjectReferences reste stable. Les manifestes étendent les choix sans nouvelle interface métier. La confirmation React complète la validation serveur qui reste unique. KISS et YAGNI. Instantané JSON nullable ajouté par V1.5.0, champs REST facultatifs et client généré cohérent en lecture, sans moteur supplémentaire. Identifiants, tests et commentaires examinés en anglais. Le catalogue accepte au plus 16 révisions avec deux appels Git séquentiels par entrée et un délai de 2 s par processus. Suivre la latence et les refus en exploitation, aucun seuil de charge imposé.

Politique errors-v1. Avant publication du présent index, build/validation/035-final/summary.json indique pass, 4 appels requis, aucune attente ni régression, full=false et promotion=false. reuse.json justifie le delta documentaire. Référence c9f227c2de47b004ec56e7d96cc9c8ca90f1f5cc102a49d361532028a0280d06, candidat 1046432f917c410b6b0c937446f1f830fd436baef669bee01fba79de0d6cb8ca au même HEAD. Huit exports complets de portée all-project-sources, profils identiques par paire, aucun diagnostic dans les deux états. Codes selon les reçus du cycle.

| Outil et profil abrégé | Fichiers avant → après | Méthode à la racine, paire de rapports dans 035-final | Code, erreurs, avertissements |
|---|---|---|---|
| javac 25 · 408f9770 | 76 → 81 | Gradle compileJava compileTestJava, javac-*.json | 0, 0, 0 |
| Checkstyle 10.26.1 · caafcf37 | 76 → 81 | Gradle checkstyleMain checkstyleTest, checkstyle-*.json | 0, 0, 0 |
| TypeScript 5.9.3 · e96ae433 | 45 → 51 | npm.cmd --prefix web run check, typescript-*.json | 0, 0, 0 |
| ESLint 10.17.0 · 54deb8f6 | 34 → 37 | npm.cmd --prefix web run lint, eslint-*.json | 0, 0, 0 |

Notifications JVM et paquets répartis entre modules dans le journal Gradle hors des diagnostics comparés. Inspection IntelliJ facultative absente, sévérités faibles inconnues.

## Exécutions vérifiées

Depuis la racine, JDK 25. Preuves privées sous build/suite3 sauf mention contraire. Les sous-ensembles ne s’ajoutent pas aux totaux.

| Commande ou cible | Résultat |
|---|---|
| Gradle ProfileTest et sélection ProjectResourceTest, npm.cmd --prefix web test -- Profile | 0, 14 succès Java dans target/*.xml et 2 web après reprise dans target/vitest-retry.log |
| Gradle checkstyleTest, UpgradedMutationTest et FreshMutationTest | 0, 58 s, 24 succès dont 12 après migration, 006/*.xml et gradle.exit |
| python -B tools/verify_project_profiles.py | 0 selon reçu 001, target/integration.log, deux phases lecture et écriture |
| .\gradlew.bat --offline --max-workers=2 --no-build-cache --rerun-tasks build | 0, 308 s, 38 tâches exécutées, 170 succès sur 21 rapports full/xml, zéro échec, erreur ou omission. full/gradle.json et gradle.log |
| npm.cmd --prefix web test | 0, 13,46 s, Vitest 4.1.12, 92 succès sur 12 fichiers, full/vitest.json et vitest.log |
| build/reprise/ui.ps1 | 46 succès Chromium en 51,4 s, build/reprise/ui.log, code numérique non relevé |
| python -B tools/workflow.py --story 035 et contrôle --missions du registre | 0, 006/workflow.exit et registre valide |

### Navigation et accessibilité

Chromium isolé, 320 × 900 et 1280 × 900. Dans les deux formulaires, Tab, flèches, espace et Entrée suivent les commandes nommées. Refus simulé, retour du focus sur la commande, sauvegarde réelle puis retour sur le champ de création ou Edit Project vérifiés. Au pointeur, confirmation et conservation du focus vérifiées séparément. Assertions de web/tests/e2e/profile-restart.mjs et mesures de target/integration.log. Aucun échec essentiel. Le stockage réel et le redémarrage sont vérifiés par la sonde dédiée, indépendamment des scénarios simulés.

Axe laisse le contraste de edit-description vide indéterminé en édition et après refus. build/reprise/filled.log conserve une règle incomplète à chaque largeur mais mesure directement le texte noir sur fond blanc à 21 pour 1. Aucun essai vocal, zoom natif, autre moteur ou certification WCAG revendiqué.

## Rapprochement

[Audit antérieur](../2026-12-27-2328-0178e43/index.md). B01 → 002 démarrage et rejeu, B02 → 003 migrations et redémarrage, UI01 → 004 accès clavier et refus, Q01 → 005 comparaisons et build, B03 → 006 deux migrations attendues dans UpgradedMutationTest.java lignes 81–82. Tous revalidés, tâche cumulative 001 comprise. Aucune fiche ouverte, aucune nouvelle tâche ni reprise corrective. Prévoir la revue humaine des preuves de livraison et la surveillance des migrations. Aucune modification produit pendant l’audit.
