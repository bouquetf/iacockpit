# Exigences non fonctionnelles et règles de validation

Décisions du 27 décembre 2026 pour IA Cockpit. Elles régissent les nouvelles spécifications, les prochains cycles et le recadrage de la #027. Les bilans historiques restent inchangés. Chaque exigence concerne uniquement les fonctionnalités et composants auxquels elle s’applique.

**O** signifie obligatoire. Une preuve absente ou un échec bloque la validation concernée. **R** signifie recommandé. Documenter les écarts sans bloquer. **N** signifie non retenu. Ces décisions sont conservées sans identifiant d’exigence active. Un défaut démontré reste à traiter au titre de l’obligation qu’il viole.

Les codes courts correspondent aux décisions utilisateur. Reprendre uniquement les identifiants obligatoires applicables dans la ligne `- NFR:` des stories et des tâches. Mentionner les recommandations suivies séparément. La revue vérifie aussi la pertinence des exclusions.

## Accessibilité

### NFR-A-001

**A1 · O** Utiliser toutes les fonctionnalités au clavier. Parcourir les actions sans souris.

### NFR-A-002

**A2 · O** Maintenir un focus visible et cohérent. Vérifier son ordre et son retour après chaque transition modifiée.

### NFR-A-003

**A3 · O** Donner un nom accessible aux champs et commandes. Contrôler leur rôle et leur nom dans l’arbre d’accessibilité.

### NFR-A-004

**A4 · O** Expliquer chaque erreur sans dépendre de la couleur. Vérifier le message et le champ concerné.

### NFR-A-005

**A5 · O** Garantir un contraste du texte normal d’au moins 4,5 pour 1. Mesurer les couleurs dans les états concernés.

**A6 · R** Préserver l’usage à 200 % de zoom. Observer les commandes et textes à ce niveau.

### NFR-A-007

**A7 · O** Vérifier les parcours concernés en priorité sur ordinateur à 1280 et 1440 px CSS, puis à 412 px CSS en portrait (référence Pixel 7). À ces trois largeurs, préserver la lecture, les actions au clavier et au pointeur, le focus visible et le contraste. Sur mobile, vérifier aussi les actions sans survol.

Les largeurs de 1920 et 768 px sont recommandées. Le contrôle à 320 px est facultatif, hors validation systématique. Un défaut limité à cette largeur ne bloque pas la livraison et ne déclenche pas de cycle de correction. Vérifier sa reproductibilité aux largeurs obligatoires avant de le classer.

**A8 · N** Exiger la restitution vocale des messages dynamiques.

**A9 · N** Imposer une recette manuelle au lecteur d’écran avant livraison.

**A10 · N** Exiger une conformité intégrale WCAG 2.2 AA.

### NFR-A-011

**A11 · O** Éviter toute nouvelle violation axe. Comparer les résultats des états concernés et analyser les résultats indéterminés.

## Ergonomie et compatibilité

### NFR-E-001

**E1 · O** Assurer l’usage sur ordinateur. Rejouer les parcours sur poste de travail.

**E2 · R** Assurer l’usage sur tablette. Vérifier le rendu et les interactions tactiles.

**E3 · R** Assurer l’usage sur smartphone. Vérifier le rendu et les interactions tactiles.

**E4 · R** Couvrir Chromium, Firefox et WebKit. Comparer les résultats des parcours.

### NFR-E-005

**E5 · O** Conserver la saisie après un refus d’enregistrement. Comparer le brouillon avant et après le refus.

### NFR-E-006

**E6 · O** Signaler l’attente et empêcher les doubles envois. Retarder la réponse et compter les mutations.

### NFR-E-007

**E7 · O** Automatiser les parcours essentiels avec Playwright. Relier chaque parcours au rapport et aux assertions métier.

**E8 · R** Comparer les captures d’écran après modification visuelle. Examiner les différences.

## Performances

**P1 · R** Définir les temps de réponse maximaux des opérations critiques. Comparer les durées aux objectifs documentés.

**P2 · R** Définir les budgets CPU et mémoire par service. Comparer consommation et budget.

**P3 · N** Imposer un test de charge à chaque modification.

**P4 · R** Mesurer les changements susceptibles d’affecter les performances. Comparer avant et après à charge identique.

**P5 · N** Bloquer toute dégradation statistiquement mesurable.

**P6 · R** Préciser les budgets dans la spécification de chaque fonctionnalité concernée. Vérifier leur présence et leurs conditions.

## Sécurité et confidentialité

### NFR-S-001

**S1 · O** Contrôler les autorisations côté serveur. Tester accès autorisé et refus sans mutation.

### NFR-S-002

**S2 · O** Exclure secrets et identifiants sensibles des rapports et journaux. Rechercher un marqueur fictif après succès et échec.

### NFR-S-003

**S3 · O** Isoler les données selon les droits de chaque projet. Tester deux projets aux accès distincts.

### NFR-S-004

**S4 · O** Tracer les opérations sensibles. Rapprocher action, contexte et résultat sans exposer de secrets.

**S5 · R** Analyser les dépendances pour détecter les vulnérabilités connues. Consigner les résultats et leur traitement.

### NFR-S-006

**S6 · O** Utiliser des données synthétiques en environnement isolé. Vérifier les cibles et l’absence d’effet sur le poste.

### NFR-S-007

**S7 · O** Interdire tout contournement de la passerelle. Vérifier les frontières et le refus d’un accès direct.

## Robustesse et intégrité

### NFR-R-001

**R1 · O** Préserver la cohérence après interruption. Comparer l’état persistant aux états valides.

### NFR-R-002

**R2 · O** Rendre idempotentes les opérations rejouables. Répéter une requête et vérifier un seul effet.

### NFR-R-003

**R3 · O** Éviter les écrasements silencieux. Soumettre deux modifications concurrentes et vérifier le conflit.

### NFR-R-004

**R4 · O** Rendre les indisponibilités compréhensibles. Vérifier l’erreur et la possibilité de reprise.

### NFR-R-005

**R5 · O** Tester les mécanismes de reprise affectés. Interrompre puis reprendre et contrôler l’état final.

**R6 · N** Simuler systématiquement panne et concurrence pour chaque story.

## Qualité et maintenabilité

### NFR-Q-001

**Q1 · O** Éviter toute nouvelle erreur de compilation, typage ou lint. Vérifier les commandes et comparer les diagnostics.

**Q2 · R** Éviter les nouveaux avertissements, y compris faibles. Les publier par sévérité.

**Q3 · R** Tolérer les avertissements existants stables et surveiller les aggravations. Comparer les occurrences.

**Q4 · R** Effectuer les inspections IntelliJ pour les changements de code. Indiquer couverture et limites.

**Q5 · R** Accepter une analyse automatisée équivalente à IntelliJ. Documenter la correspondance des règles et du périmètre.

### NFR-Q-006

**Q6 · O** Revoir systématiquement SOLID, DRY, KISS et YAGNI. Consigner pour chaque axe le constat ou la justification de non-applicabilité.

### NFR-Q-007

**Q7 · O** Interdire cycles et dépendances prohibées entre modules. Vérifier leur détection sur les frontières concernées.

**Q8 · N** Imposer un pourcentage minimal de couverture du code.

### NFR-Q-009

**Q9 · O** Ajouter un test de non-régression à chaque correction automatisable. Vérifier le défaut puis la correction ou justifier la limite.

## Infrastructure CI/CD

**C1 · R** Détecter la révision en moins de 60 secondes hors arrêt. Mesurer depuis le changement Git.

### NFR-C-002

**C2 · O** Limiter à une exécution active par branche. Vérifier les intervalles sur demandes concurrentes.

### NFR-C-003

**C3 · O** Limiter à deux exécutions actives sur le cluster. Mesurer le pic global.

**C4 · R** Viser 30 minutes cumulées maximum par tentative, reprises incluses. Publier la durée.

**C5 · R** Viser par runner 4 CPU, 8 Gio de mémoire et 10 Gio temporaires. Relever les ressources et la saturation.

### NFR-C-006

**C6 · O** Relier les preuves au candidat exact. Vérifier SHA, parents, pipeline, build et empreintes.

### NFR-C-007

**C7 · O** Bloquer la promotion si une preuve obligatoire manque, est périmée ou incohérente. Tester omission et substitution.

### NFR-C-008

**C8 · O** Conserver les rapports après échec et nettoyage. Relire le diagnostic expurgé hors ligne.

**C9 · R** Préserver la lisibilité à 80 et 120 colonnes. Examiner les sorties aux deux largeurs.

### NFR-C-010

**C10 · O** Isoler les exécutions concurrentes. Vérifier l’absence d’accès croisé aux réseaux, volumes et données.

### NFR-C-011

**C11 · O** Ne laisser aucune ressource résiduelle après nettoyage. Comparer les inventaires avant et après.

**C12 · N** Répéter systématiquement chaque qualification sur deux installations vierges.

**C13 · N** Imposer une revue humaine indépendante de toutes les preuves avant chaque promotion en test.

## Workflow de validation

### NFR-W-001

**W1 · O** Limiter les contrôles aux exigences applicables. Justifier les exclusions par le périmètre et le diff.

### NFR-W-002

**W2 · O** Définir les exigences produit à la spécification. Vérifier les liens entre source, story, tâche et preuve.

### NFR-W-003

**W3 · O** Soumettre toute exigence nouvelle à arbitrage utilisateur avant de la rendre bloquante. Conserver la décision.

### NFR-W-004

**W4 · O** Laisser les explorations non réalisées hors des blocages. Les identifier séparément au bilan.

### NFR-W-005

**W5 · O** Accepter une preuve automatique suffisante sans répéter la manipulation. Vérifier que l’assertion couvre le résultat.

**W6 · N** Relancer tous les tests après chaque tâche.

### NFR-W-007

**W7 · O** Tester chaque tâche de façon ciblée puis exécuter les suites complètes applicables en fin de story. Vérifier les rapports.

### NFR-W-008

**W8 · O** Réutiliser les preuves valides à contenu et environnement inchangés si la politique de livraison le permet. Contrôler les empreintes.

### NFR-W-009

**W9 · O** Inscrire au backlog tout défaut antérieur hors périmètre. Citer son origine et sa preuve.

**W10 · N** Mobiliser systématiquement tous les spécialistes à chaque story.
