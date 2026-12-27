# Concurrence et focus — vérifications du 25 décembre

Images, isolement et profils de [la série de témoins](combinaisons.md). Coordinateur seul. Deux appels externes à ci.qualification_metrics.concurrency dans deux piles distinctes, après rétablissement du périmètre applicatif 97325e7 sans mutation témoin. Reprise de l’observateur, trois demandes par lot sur deux branches. Un observateur complémentaire lit les compteurs cgroup v2 des conteneurs étiquetés. Sortie 1 à chaque lot car l’assertion de succès Jenkins échoue sur le paquet combiné. Les deux avances rapides passent à chaque fois. Ne pas reprendre les seuils du cycle 003 comme validation actuelle.

## Premier essai, 14h27–14h34

Le nettoyage automatique du cluster à la sortie de concurrency a supprimé l’archive avant extraction du détail. Seul le motif général est établi. Les mesures CPU confirment l’application des quotas, avec des périodes de limitation. Aucun franchissement mémoire, OOM ou limite de processus dans les échantillons relevés. Les relevés discontinus ne permettent pas d’établir zéro saturation de l’hôte. La sonde n’a pas pu terminer le contrôle des intervalles et des délais après l’échec.

```text
93685b22a2754960a03130a46c4ac245 admission delay (ms) 122
51413da384614b73a448cf227a575e91 admission delay (ms) 134
93685b22a2754960a03130a46c4ac245 admission delay (ms) 122
51413da384614b73a448cf227a575e91 admission delay (ms) 134
e22ed998e94f40308630b7f57edcb946 admission delay (ms) 89
agent2 93685b22a2754960a03130a46c4ac245 package PASS 3626 verified
agent1 51413da384614b73a448cf227a575e91 package PASS 55280 verified
agent2 93685b22a2754960a03130a46c4ac245 combined-package FAIL 62300 package browser checks failed
agent1 e22ed998e94f40308630b7f57edcb946 package PASS 51063 verified
OBS 51413da384614b73a448cf227a575e91 runner-or-db cff61db681 34 400000 100000 2425802752 8589934592 nr_periods=1060 nr_throttled=159 throttled_usec=26924849 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 93685b22a2754960a03130a46c4ac245 runner-or-db 3dcdb30c98 34 400000 100000 2421497856 8589934592 nr_periods=1064 nr_throttled=159 throttled_usec=27062030 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 93685b22a2754960a03130a46c4ac245 runner-or-db 82f5036c5d 35 400000 100000 2428219392 8589934592 nr_periods=1060 nr_throttled=145 throttled_usec=24332920 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS e22ed998e94f40308630b7f57edcb946 runner-or-db 331b0dbf2f 34 400000 100000 2388434944 8589934592 nr_periods=1056 nr_throttled=143 throttled_usec=23723063 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
```

## Deuxième essai, 14h34–14h41

Conserver avant démontage les rapports filtrés via verified_passes et print_reports dans le bloc finally externe. Interroger cpu.stat, cpu.max, memory.events, pids.events, memory.current et memory.max. Les champs OBS donnent tentative, catégorie, ID court, nombre de relevés, quota et période CPU en microsecondes, maximum mémoire observé et limite en octets, puis compteurs. Le calcul du ratio instantané à 4,02 du cycle précédent ne mesure pas directement ces limitations. Les compteurs de limitation ne prouvent pas la cause du défaut.

```text
136d4d0c3a1a4efb9defd45c7cfd873d admission delay (ms) 107
a0f3487a9a7144cf998d82546cd5dafa admission delay (ms) 124
136d4d0c3a1a4efb9defd45c7cfd873d admission delay (ms) 107
a0f3487a9a7144cf998d82546cd5dafa admission delay (ms) 124
4061602b237846e8a8c795b162196455 admission delay (ms) 77
agent1 136d4d0c3a1a4efb9defd45c7cfd873d package PASS 4299 verified
agent2 a0f3487a9a7144cf998d82546cd5dafa package PASS 54238 verified
agent1 136d4d0c3a1a4efb9defd45c7cfd873d combined-package FAIL 58302 package browser checks failed
agent2 4061602b237846e8a8c795b162196455 package PASS 50815 verified
UI 4d35c929b3fb751f861b35b7c47bf55cd2d61a3284d6fe65c5e4879de4c12492 52857 ms 1 47 cases 13 axe checks 0 incomplete 0 violations 0 missing traces
release 8 109 failed toBeFocused body
REPORT 136d4d0c3a1a4efb9defd45c7cfd873d FAILURE
UI 31aa6f849c349b683b6bbf8dacf54a94d00033af31591d5f18e10b2e7d5a15c2 49242 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
REPORT a0f3487a9a7144cf998d82546cd5dafa SUCCESS
UI 53584457ec7c1f49b9ff62f58141a33fac88fad4307a626fffa6aa65ed45e298 45809 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
REPORT 4061602b237846e8a8c795b162196455 SUCCESS
OBS 136d4d0c3a1a4efb9defd45c7cfd873d runner-or-db 140cd8107b 1 200000 100000 45391872 1073741824 nr_periods=57 nr_throttled=0 throttled_usec=0 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS a0f3487a9a7144cf998d82546cd5dafa runner-or-db cb43eb6a8c 1 200000 100000 39059456 1073741824 nr_periods=58 nr_throttled=0 throttled_usec=0 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 136d4d0c3a1a4efb9defd45c7cfd873d runner-or-db a60e7f80c1 15 400000 100000 2494443520 8589934592 nr_periods=1059 nr_throttled=151 throttled_usec=24914068 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS a0f3487a9a7144cf998d82546cd5dafa runner-or-db 434ba7b0d1 15 400000 100000 2613936128 8589934592 nr_periods=1057 nr_throttled=149 throttled_usec=24392425 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 136d4d0c3a1a4efb9defd45c7cfd873d runner-or-db 757a81d456 15 100000 100000 87379968 1073741824 nr_periods=220 nr_throttled=3 throttled_usec=14997 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS a0f3487a9a7144cf998d82546cd5dafa runner-or-db a0c3fa0f93 15 100000 100000 87138304 1073741824 nr_periods=229 nr_throttled=3 throttled_usec=7991 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 136d4d0c3a1a4efb9defd45c7cfd873d runner-or-db f9e59b9922 2 200000 100000 50049024 1073741824 nr_periods=103 nr_throttled=0 throttled_usec=0 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS a0f3487a9a7144cf998d82546cd5dafa app c5966c43ca 6 200000 100000 342810624 5368709120 nr_periods=424 nr_throttled=10 throttled_usec=171111 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS a0f3487a9a7144cf998d82546cd5dafa db 7043356323 6 100000 100000 82907136 1073741824 nr_periods=274 nr_throttled=1 throttled_usec=3771 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS a0f3487a9a7144cf998d82546cd5dafa browser 89d6b9bd16 5 200000 100000 636805120 3221225472 nr_periods=414 nr_throttled=45 throttled_usec=941457 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 136d4d0c3a1a4efb9defd45c7cfd873d runner-or-db 855ddae8e6 14 400000 100000 2513076224 8589934592 nr_periods=1025 nr_throttled=134 throttled_usec=24267441 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 136d4d0c3a1a4efb9defd45c7cfd873d runner-or-db de6ba8eb70 14 100000 100000 86802432 1073741824 nr_periods=216 nr_throttled=2 throttled_usec=2119 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 4061602b237846e8a8c795b162196455 runner-or-db 4afa9220df 2 200000 100000 44105728 1073741824 nr_periods=102 nr_throttled=0 throttled_usec=0 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 4061602b237846e8a8c795b162196455 runner-or-db 463c84c62b 14 400000 100000 2431262720 8589934592 nr_periods=1021 nr_throttled=139 throttled_usec=24605565 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 4061602b237846e8a8c795b162196455 runner-or-db 04dfecf592 14 100000 100000 86732800 1073741824 nr_periods=222 nr_throttled=3 throttled_usec=6608 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 136d4d0c3a1a4efb9defd45c7cfd873d app cc1efe5425 7 200000 100000 362016768 5368709120 nr_periods=423 nr_throttled=9 throttled_usec=164309 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 136d4d0c3a1a4efb9defd45c7cfd873d db 537208e807 7 100000 100000 84414464 1073741824 nr_periods=266 nr_throttled=3 throttled_usec=6239 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 136d4d0c3a1a4efb9defd45c7cfd873d browser 709a4bfe79 6 200000 100000 578195456 3221225472 nr_periods=434 nr_throttled=63 throttled_usec=981105 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 4061602b237846e8a8c795b162196455 app ec2ca8f224 6 200000 100000 362106880 5368709120 nr_periods=367 nr_throttled=9 throttled_usec=256055 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 4061602b237846e8a8c795b162196455 db 10a80218b4 6 100000 100000 82710528 1073741824 nr_periods=247 nr_throttled=2 throttled_usec=3026 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
OBS 4061602b237846e8a8c795b162196455 browser 251efa4a16 5 200000 100000 660824064 3221225472 nr_periods=359 nr_throttled=34 throttled_usec=412247 memory-max=0 memory-oom=0 memory-oom_kill=0 pids-max=0
```

Échec vérifié du cas `packaged workflow pointer at 320 CSS pixels scale 1` par son identifiant SHA-256 `548c30c8f7f95acac483b98e491c9595ba9cc41aaef831385a591d0b889b1613`. La ligne 109 de ci/runner/release.test.ts attend le focus sur **Edit Project** après **Project saved.** Le témoin enregistre body et ne détecte pas de passage préalable par le bouton. Durée 5 484 ms. Trace expurgée de 39 étapes `HPPPEPEPEPPEPPPEPEPEPEPPEEPEPPEEEEEPXHH`, 781 835 octets de trace source, SHA-256 `48f48f1544a84a7b4a753a8a78337b30aa18e87ade2c23598b9d6b41ad5e42d5`. Aucun DOM ni contenu réseau brut conservé.

## Série isolée et preuves négatives

Nouvelle paire compatible issue de 97325e7, tentative 486125724a5e4e1685742b56afa1c631. Aucun lien de promotion entre ces builds. Paquet puis manifeste en SHA-256 ci-dessous. Sur copie privée jetable, substituer séparément chaque champ de premier niveau des deux manifestes et chaque fichier de rapport. Rejeter aussi le paquet altéré puis vérifier le retour aux deux manifestes d’origine. Les vérifications passent, y compris le refus de promotion en l’absence de revue. Un manifeste source modifié peut aussi invalider le lien de la combinaison. Ces refus ne démontrent pas à eux seuls une validation sémantique de chaque champ.

```text
Jenkins +0.0s serial id=486125724a5e4e1685742b56afa1c631 sha=1359e830c4abecd723b0a9b230aec4f2373dc193 state=running
Jenkins +311.6s serial id=486125724a5e4e1685742b56afa1c631 sha=1359e830c4abecd723b0a9b230aec4f2373dc193 state=finished
Batch complete: 1 attempts in 311.6s
UI 78e64562d8df0a08fcccd2c245c75375928465f0f4631a09b61b7bf9a92b384c 44736 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
PACKAGE 78e64562d8df0a08fcccd2c245c75375928465f0f4631a09b61b7bf9a92b384c 25c666ff087c9d37b6f44c0ba2465cb573b2bc27410137ebd81e6dacd5751af4
REFUSED manifest 46 reports 12
REFUSED altered package, restored
```

## Mesure directe du focus

Servir à chaque fois le paquet exact de cette dernière série, empreinte revérifiée avant extraction, PostgreSQL neuf, réseau interne sans port publié. Cinq sessions Playwright de huit parcours chacune. Chaque observation lit document.activeElement avant toute nouvelle Tab ou action de reprise. Après la réponse 503, contrôler le brouillon puis réessayer et attendre la confirmation. Au pointeur doubler le clic de reprise sous attente contrôlée. Les contrôles axe additionnels de l’état erreur sont distincts des 14 contrôles de la qualification.

| Série | Largeur CSS | Saisie | Après 503 | Dans la fenêtre | Après succès | Axe incomplet après 503 |
|---|---:|---|---|---|---|---|
| 1 | 1280 | keyboard | Save Project | oui | Edit Project | 1 |
| 1 | 1280 | pointer | Save Project | oui | Edit Project | 1 |
| 1 | 390 | keyboard | Save Project | oui | Edit Project | 1 |
| 1 | 390 | pointer | Save Project | oui | Edit Project | 1 |
| 1 | 320 | keyboard | Save Project | oui | Edit Project | 1 |
| 1 | 320 | pointer | Save Project | oui | Edit Project | 1 |
| 1 | 640 | keyboard | Save Project | non | Edit Project | 1 |
| 1 | 640 | pointer | Save Project | non | Edit Project | 1 |
| 2 | 1280 | keyboard | Save Project | oui | Edit Project | 1 |
| 2 | 1280 | pointer | Save Project | oui | Edit Project | 1 |
| 2 | 390 | keyboard | Save Project | oui | Edit Project | 1 |
| 2 | 390 | pointer | Save Project | oui | Edit Project | 1 |
| 2 | 320 | keyboard | Save Project | oui | Edit Project | 1 |
| 2 | 320 | pointer | Save Project | oui | Edit Project | 1 |
| 2 | 640 | keyboard | BODY | non | Edit Project | 1 |
| 2 | 640 | pointer | Save Project | non | Edit Project | 1 |
| 3 | 1280 | keyboard | BODY | non | Edit Project | 1 |
| 3 | 1280 | pointer | BODY | non | Edit Project | 1 |
| 3 | 390 | keyboard | BODY | non | Edit Project | 1 |
| 3 | 390 | pointer | BODY | non | Edit Project | 1 |
| 3 | 320 | keyboard | BODY | non | Edit Project | 1 |
| 3 | 320 | pointer | BODY | non | Edit Project | 1 |
| 3 | 640 | keyboard | BODY | non | Edit Project | 1 |
| 3 | 640 | pointer | BODY | non | Edit Project | 1 |
| 4 | 1280 | keyboard | BODY | non | Edit Project | 1 |
| 4 | 1280 | pointer | BODY | non | Edit Project | 1 |
| 4 | 390 | keyboard | BODY | non | Edit Project | 1 |
| 4 | 390 | pointer | BODY | non | Edit Project | 1 |
| 4 | 320 | keyboard | BODY | non | Edit Project | 1 |
| 4 | 320 | pointer | BODY | non | Edit Project | 1 |
| 4 | 640 | keyboard | BODY | non | Edit Project | 1 |
| 4 | 640 | pointer | BODY | non | Edit Project | 1 |
| 5 | 1280 | keyboard | Save Project | oui | Edit Project | 1 |
| 5 | 1280 | pointer | Save Project | oui | Edit Project | 1 |
| 5 | 390 | keyboard | Save Project | oui | Edit Project | 1 |
| 5 | 390 | pointer | Save Project | oui | Edit Project | 1 |
| 5 | 320 | keyboard | Save Project | oui | Edit Project | 1 |
| 5 | 320 | pointer | Save Project | oui | Edit Project | 1 |
| 5 | 640 | keyboard | Save Project | non | Edit Project | 1 |
| 5 | 640 | pointer | Save Project | non | Edit Project | 1 |

Séries 1 et 2, refus immédiat et description vide. À 640 × 400 CSS (simulation, pas un zoom natif) le bouton est parfois sous la fenêtre après erreur, bord supérieur à 405 px et inférieur à 453 px au pointeur. Axe indique color-contrast sur #edit-description vide, cause emptyValue. Série 3, refus retardé de 300 ms et description renseignée. Les 8 essais perdent le focus après erreur. Contre-épreuve 4 avec retard et description vide, 8 pertes sur 8. Contre-épreuve 5 avec réponse immédiate et description renseignée, 0 perte sur 8 mais bouton hors fenêtre à 640 × 400 CSS. Au total, 16 pertes sur 16 avec délai et 1 sur 24 sans délai imposé. Contrôle du contraste incomplet dans les 40 états d’erreur. Lorsque la description contient du texte, la raison passe à elmPartiallyObscured sur #edit-description. L’absence de violation détectée ne prouve donc pas la conformité du contraste. Zéro violation axe signalée sur ces états complémentaires. Le focus après succès revient au bouton dans cette série isolée, sans effacer l’échec observé sous concurrence. Examiner notamment la désactivation pendant save.isPending et le retour via requestAnimationFrame de ProjectEditor.tsx. Aucune modification du produit ou des tests.
