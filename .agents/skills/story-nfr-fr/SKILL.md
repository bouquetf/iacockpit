---
name: story-nfr-fr
description: Évaluer les risques non fonctionnels du projet avant développement puis mesurer les critères retenus pendant la validation.
---

# Stratégie non fonctionnelle

## Avant réalisation

Confier à qa_nonfunctional l’étude de la story, du contexte d’usage, des données, de la pile, des dépendances et des incidents connus. Lire les exigences et preuves de référence existantes. Pour chaque famille décider requis, exploratoire ou non applicable avec justification. Consigner dans docs/stories/NNN/non-fonctionnel.md ou dans le dossier d’audit si la story est absente. Un audit ne modifie pas les décisions antérieures.

| Risque déclencheur | Preuve possible | Agent |
|---|---|---|
| Latence, volume, concurrence | distribution p50/p95 sur un jeu fixe, débit, mémoire, erreurs sous charge bornée | qa_performance |
| Disponibilité, reprise, stockage | interruption contrôlée et restauration sur copie jetable, intégrité, délais et pertes | qa_robustesse |
| Confidentialité, droits, dépendances | tests de refus et de non-divulgation, analyse défensive des dépendances et journaux | qa_securite |
| UI, compatibilité, accessibilité | parcours clavier, focus et zoom, états limites, axe, navigateurs supportés | qa_accessibilite et qa_navigation |
| Maintenabilité et portabilité | build depuis clone propre, duplication de règles, migrations, environnements supportés | qa_architecture et qa_statique |
| Observabilité | erreur simulée, diagnostic corrélable sans données sensibles | qa_nonfunctional |

Pour chaque risque retenu noter identifiant, critère associé, objectif et source, métrique et unité, charge, jeu de données, préchauffage, répétitions, environnement et ressources, seuil et règle de décision, outil/version, coût, étape, agent et rapport. Exemple de protocole pour une liste locale, comparer sur la même machine les p95 de trois séries après préchauffage avec le même jeu synthétique. Définir les tailles et le seuil avant les mesures. Ne pas inventer un SLO universel. Sans exigence, mesurer une référence et proposer un budget relatif motivé. Si la cible indispensable reste indéterminée, signaler le besoin d’arbitrage. Toute nouvelle dépendance passe par qa_strategy et fix_outillage.

## Pendant et après

Au niveau tâche lancer une sonde courte si le risque est touché. En vague 4 faire mesurer les scénarios requis par les spécialistes, en série pour les mesures partageant les ressources. Borner durée, concurrence et espace, surveiller et interrompre en cas de saturation. Utiliser uniquement des données synthétiques et cibles isolées autorisées. Vérifier le nettoyage. Archiver méthode, valeurs observées, dispersion, écarts, version et limites. En vague 6 un seuil obligatoire dépassé ou non mesuré impose NO GO. Ne pas modifier le seuil après observation. Conserver les tendances exploratoires hors des corrections obligatoires.
