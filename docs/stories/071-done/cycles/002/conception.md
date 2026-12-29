# Convergence Jenkins

C1 et C2 exigent un inventaire en lecture seule. Comparer le pipeline chargé à la source de confiance, les propriétaires, les volumes, les files et les exécutions. Une provenance incertaine impose de conserver la pile. Laisser les qualifications en place protège les preuves mais ne résout pas la dispersion des résultats.

C3 à C7 exigent une répétition sur copie isolée avant toute opération réelle. Suspendre les lanceurs, rapprocher les tentatives, sauvegarder et tester la restauration. Préserver les jobs étrangers, archiver les trois anciens jobs attribués, réappliquer les deux pipelines et ne reprendre qu’un observateur. Contrôler le registre, les archives et les rapports par tentative, SHA, job et build. En cas d’écart, suspendre, restaurer sur copie et garder les qualifications.

Distinguer validation du logiciel et recette permanente. Aucun retrait sans accord distinct sur inventaire, nouvelle preuve d’inactivité et conservation des preuves uniques. La commande par défaut reste en lecture seule. Aucune modification du cockpit.
Ne jamais appeler reconcile lors de la lecture du registre car cette opération écrit. Tester une tentative en attente.
