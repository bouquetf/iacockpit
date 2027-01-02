# Validation indépendante de la story 036 — NO GO

30 décembre 2026, audit unique sur story/036. Base, ancêtre commun et HEAD a9f96ce1eb9c588b4b57bbc43f0b67fb801ff3ec. Candidat local gelé cb89bf6984282545fc5b93efb480a94bc57048e47764dcdf9ba3314ef522e393. Les 217 tests réussissent. Deux résultats obligatoires restent à démontrer pour CA3. Aucun écrasement ni échec permanent de reprise constaté.

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P1 | À corriger | fix_backend | Aucun | Prouver un seul succès et un conflit 409 entre demandes simultanées divergentes |
| [B02](B02.md) | P1 | À corriger | fix_backend | Aucun | Retrouver la procédure initiale après rétablissement du dépôt |

- Cause stable : instructions.concurrent-conflict.unverified
- Cause stable : instructions.repository-recovery.unverified

Premier audit de la story. Trois changements suivis et huit nouveaux fichiers produit hors index. Aucune suppression, aucun autre changement produit ni changement indexé. git diff --check propre. Rapports, registre et conversion seuls autorisés en écriture dans les documents. Aucune correction, validation de livraison, publication ou exécution des nouvelles tâches. Les dossiers de compilation et les preuves locales sont ignorés par Git.

## Critères et preuves

[Story](../../story.md) · [tâche 001](../../story/task-001-done.md) · [spécification](../../../../specification/specification.md) lignes 163,240 · [SKL-01](../../../../reference/specification-cockpit-local.md) lignes 265–275,483 · [protocole](../../cycles/001/non-fonctionnel.md) · [exigences](../../../../specification/exigences-non-fonctionnelles.md). Les lignes se rapportent aux classes du [dossier de revue](avis.md). J désigne InstructionJourneyTest, U désigne InstructionTest. Même candidat pour toutes les observations.

| Critère · tâche 001 | Attendu et risque | Observé et preuve |
|---|---|---|
| CA1 | Un profil approuvé et une étape sélectionnent les règles, le prompt et la procédure du bon agent au même commit | Deux agents distincts, ordre correct, refus d’un profil absent ou sans paquet. J:54–95, U:54–73 |
| CA2 | Aucune lecture hors paquet ou sans demande, refus sans journal partiel | Liste des lectures Git observée au SHA A, deux références ordonnées puis aucune pour l’autre agent. Chemins ambigus, lien, absence, manifeste incorrect et volume excessif refusés. J:73–95,138–147, U:67–130 |
| CA3 et SKL-01 lot 1 | Le passage à B pendant la lecture et le changement de profil ne doivent pas remplacer la procédure de A | InstructionRepository:40–49 déplace HEAD en cours de lecture. J:73–126 retrouve le contexte initial sur deux reprises, sans nouveau journal. Révocation ou dépôt absent interdisent la reprise, métadonnées conservées. Voir aussi R3 |

Le parcours de bout en bout passe par le service CDI de préparation, le vrai lecteur Git et PostgreSQL dans des transactions distinctes. Identité synthétique et catalogue configuré par le test. Aucune exécution d’agent, aucun redémarrage du processus. La comparaison métier est au lot 2.

## Exigences non fonctionnelles

Toutes les lignes concernent la tâche 001. Contrôle en une passe sans préchauffage, deux reprises, deux appels simultanés, aucune fuite ni divergence admise.

| Exigence | CA | Attendu | Observation et preuve |
|---|---|---|---|
| NFR-S-001 | 1–3 | Droits actuels sans mutation interdite | J:111–131, accès refusés et compte inchangé |
| NFR-S-002 | 2–3 | Aucun texte sensible | J:138–147,167–173, absence du marqueur dans erreurs, journal et rapports contrôlés |
| NFR-S-003 | 2–3 | Cloisonner deux projets | J:86–95,111–118, même tentative, résultats distincts et retrait de propriété |
| NFR-S-004 | 3 | Corréler préparation et résultat | J:78–87, InstructionEntry:13–30, clé, étape, agent, SHA et lectures constatées |
| NFR-S-006 | 1–3 | Isolation | Dépôt bare iac036 temporaire, PostgreSQL 17 jetable en mémoire, ports dynamiques, arrêt vérifié |
| NFR-S-007 | 2–3 | Imposer la passerelle | InstructionService:63–95, ProjectService:55–68, appels directs refusés dans J:111–131 et contrôles de frontières |
| NFR-R-001 | 2–3 | État persistant atomique | J:138–147, une référence manque après une première lecture valide, zéro ligne |
| NFR-R-002 | 3 | Un effet par tentative | J:97–103,149–164, rejeux et concurrence identique, une seule nouvelle ligne |
| NFR-R-003 | 3 | Deux modifications concurrentes divergentes doivent renvoyer un conflit | J:104–108,149–164, 409 séquentiel et concurrence identique uniquement. Preuve manquante |
| NFR-R-004 | 3 | Signaler une indisponibilité et conserver la possibilité de reprendre | J:118–127, refus explicite sans repli et journal intact. Possibilité de reprise après rétablissement du dépôt non vérifiée |
| NFR-R-005 | 3 | Reprendre après interruption | J:66–103,138–147, nouvelle préparation après lecture avortée, puis reprises depuis la trace persistée |
| NFR-Q-001 | 1–3 | Zéro erreur nouvelle | Voir diagnostics comparés |
| NFR-Q-006 | 1–3 | Revue de conception | Avis v5 ci-joint, axes SOLID, DRY, KISS, YAGNI |
| NFR-Q-007 | 1–3 | Contrôler cycles et frontières | verifyModules, build.gradle.kts:112–196 et tests de frontières |
| NFR-Q-009 | 1–3 | Régression de chaque correction | Aucune correction dans cet audit. Conserver l’oracle de conflit dans la tâche corrective |
| NFR-W-001 | 1–3 | Limiter le périmètre | Exclusions justifiées ci-dessous |
| NFR-W-002 | 1–3 | Relier la source aux preuves | Matrices ci-dessus, anciens critères textuels rapprochés manuellement |
| NFR-W-003 | 1–3 | Arbitrer tout nouveau seuil | Aucun seuil ajouté |
| NFR-W-004 | 1–3 | Séparer les explorations | Latence et IDE hors décision |
| NFR-W-005 | 1–3 | Éviter la répétition manuelle | Assertions J et U relues, aucun rejeu manuel |
| NFR-W-007 | 1–3 | Incrément puis suite finale | Rapports ciblés et globaux ci-après |
| NFR-W-008 | 1–3 | Réemployer les preuves fraîches | Révision 3, 259 entrées applicatives et 16 de qualité contrôlées, aucun écart |
| NFR-W-009 | 1–3 | Signaler les antériorités | [Backlog de préparation](../../preparation/suivi.md), tools/verify_project_profiles.py:112,119 attend déjà 1.5.0 malgré 1.6.0 en base |

### UI et exclusions

Non applicable aux écrans, états, navigateurs, dimensions et modes de saisie. Aucun appel de production au nouveau service CDI, aucune donnée web ni route ajoutée ou modifiée. Le sélecteur ProfileChoice.tsx:28–36 garde le même contrat pour les profils réguliers, sans changement de parcours. Pas de scénario graphique, Playwright ou axe. Familles A, E et C sans modification de parcours, d’ergonomie ou de CI. Dépendances inchangées. Pas d’inspection IDE, de mesure de latence ou d’intrusion. Aucune certification d’accessibilité.

## Diagnostics et commandes

Politique errors-v1 du [plan](../../cycles/001/plan.json). Toutes les commandes partent de la racine du candidat, ou de la copie de référence sans Git sous build/iac036/base, npm dans le sous-dossier web. Rapports privés sous build/iac036. Empreintes du snapshot comparé, différentes du périmètre applicatif gelé car elles incluent les fichiers documentaires présents à la collecte. Référence 91bb9fcad3ee05fd85339509732b4c14d7fb317bf88ad5b221d4198f9d43c0ef et candidat 721528b883aa53ec8d3cad915d1379af204036c566fcd5f442c2001b73025287 au même HEAD. Seuls les comptes rendus et la planification ont évolué ensuite. Scripts collect.ps1 base puis candidate, report.py, contrôle des blobs, classes et listes couvertes. Gradle 9.9.4 hors ligne, deux workers, sans cache de résultats, compileJava compileTestJava checkstyleMain checkstyleTest --rerun-tasks --continue --warning-mode all. 35 tâches par côté en 63 puis 65 s.

| Outil et profil | Périmètre base → candidat | Méthode et preuve sous diag | Code | Erreurs / avertissements sources |
|---|---|---|---|---|
| javac 25.0.5.1, Xlint:all | 97 → 103 | compileJava et compileTestJava, javac.json | 0 / 0 | 0 / 0 |
| Checkstyle 10.26.1, règles dépôt | 97 → 103 | checkstyleMain et checkstyleTest, checkstyle.json | 0 / 0 | 0 / 0 |
| TypeScript 5.9.3, tsconfig | 68 → 68 | npm.cmd run check, typescript.json | 0 / 0 | 0 / 0 |
| ESLint 10.17.0, configuration projet | 41 → 41 | npm.cmd run lint, eslint.json | 0 / 0 | 0 / 0 |
| JetBrains, recommandé | Non inspecté | Hors plan obligatoire | N/A | Inconnus, faibles comprises |

Comparaisons par tools/diagnostics.py puis tools/validation_summary.py --target a9f96ce --policy errors-v1 avec les quatre paires reference/candidate, code 0. diag/start.json et summary.json, pass, quatre appels frais, zéro attente et zéro régression. Ni qualification complète ni promotion. 28 avertissements classfile Vert.x de chaque côté, notifications JVM d’accès natif et paquets répartis Quarkus distincts des sources, aucun diagnostic de source nouveau.

- run.ps1 fast, commande exacte dans la [tâche 001](../../story/task-001-done.md), code 0 en 75 s, iac036-fast-cc6cc0fc/test, 19 InstructionTest et 13 ProfileTest, 8 XML Checkstyle sur 103 fichiers sans diagnostic.
- run.ps1 targeted, code 0 en 46 s, iac036-targeted-89df93ae/test, 1 InstructionJourneyTest, 12 UpgradedMutationTest et 25 ProjectResourceTest. Aucun échec, erreur ni omission sur les 70 cas ciblés.
- run.ps1 final après réservation unique start sur révision 3. `.\gradlew.bat --offline --no-daemon --max-workers=2 build --no-build-cache --rerun-tasks --continue --warning-mode all`, code 0 en 172 s, 42 tâches exécutées. iac036-final-433829c8/test et gradle.log, 28 XML JUnit, 217 tests sans échec, erreur ni omission, dont GatewayBoundaryTest (4), ModelDraftBoundaryTest (2), ProjectActionsBoundaryTest (1). Sous-modules sans tests locaux, tests du module racine. verifyModules exécuté dans le build, vérifie les deux blocs de frontières. buildWeb et quarkusBuild réussis, build/quarkus-app/quarkus-run.jar présent. PostgreSQL 17 jetable arrêté.
- Aucune suite Vitest ou navigateur requise sur ce périmètre. Aucun changement de contrat généré. Passes indépendantes v2 à v15 suivies dans le [journal](suivi.md), permissions dans le [registre](missions.json). La vague 5 de correction est hors mandat.

## Avis indépendants et suite

- v13. Traçabilité défavorable. Les 23 identifiants NFR sont rapprochés de la tâche 001, des critères et des comportements. Contrôles et exclusions cohérents sauf R3 et R4 sans preuve suffisante. Les 259 entrées applicatives et 16 de qualité correspondent. Aucun cycle antérieur à comparer.
- v14. Gouvernance favorable. Les 25 missions déclarées à ce stade disposent d’un profil. Auteur unique, 11 changements produit autorisés, relecture distincte, un cycle, affectation spécialisée conforme au prompt dont l’empreinte est celle du plan. Coût et isolation effective non vérifiables par le seul registre.

- v15. Synthèse défavorable. Les contrôles exécutés ont réussi. L’absence de preuve obligatoire sur les deux situations de CA3 empêche le GO.

La [revue de conception](avis.md) v5 confirme la séparation entre transaction et lecture, l’extension par manifeste, la substitution par le dépôt de test réel, l’interface limitée à trois opérations et les frontières du module. DRY, surveiller la borne répétée de 16 références. KISS, la capture large des erreurs protège les contenus mais peut compliquer le diagnostic. YAGNI, aucune infrastructure anticipée. Aucun défaut de contrat constaté.

Suggestions hors blocages pour la revue humaine. Vérifier la rétention des commits approuvés. Surveiller la durée des lectures et l’attente du verrou par projet, les erreurs et expirations sans exposer de contenu. Des tests à 16 références et sur les modes de fichier du catalogue pourraient compléter les cas actuels. Aucune valeur cible de latence ajoutée. Ni approbation d’intégration ni décision de déploiement.

Pour une reprise expressément autorisée, traiter une fiche à la fois puisque les deux touchent le même test.

```text
$validation-workflow-fr story 036 base a9f96ce avec corrections fiche docs/stories/036/validation/20261230-0020-a9f96ce/B01.md
```

## Conversion

B01 → 002 et B02 → 003. Deux tâches P1 créées sans réemploi ni dépendance, disponibles dans cet ordre. Confier à fix_backend puis à qa_robustesse en relecture, une tâche à la fois sur le test partagé. Aucun blocage externe, aucun constat résolu. Contrôle strict et workflow.py --story 036 réussis. Format historique sans correspondance NFR automatique, rapprochement vérifié manuellement.
