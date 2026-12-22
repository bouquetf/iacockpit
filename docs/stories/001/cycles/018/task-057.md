# Tâche 057 — clôturée

Sur a9341fc le 22 décembre, env18 (fix_outillage, 00 h 02 à 00 h 04) puis cycle18r57 (qa_statique, 00 h 04 à 00 h 07). Relecture favorable des 17 XML et des 26 empreintes. Les scripts `python -B build/validation/env018/run.py` et `python -B build/validation/env018/verify.py` terminent avec le code 0.

Sur copies des 24 exemples définitifs, quatre passages inspect.bat -v2 avec Project Default inchangé, IntelliJ 2026.3.2 IU-263.9005.84, JRE 25.0.5.1. Sans sélection, 264 avertissements sur 22 exemples. Avec sélection, zéro. Le retrait de baseUrl rétablit 49 avertissements sur 13 fichiers, la restauration revient à zéro. HttpClientUnresolvedVariable reste actif au niveau WARNING (extension 263.9005.84). Les 104 valeurs synthétiques autorisées restent locales. Aucune requête envoyée.

Sur le projet, ide018/http-selected.json confirme les 24 sélections sur les chemins définitifs. Contrôle à la volée ide017/httpfinal.json puis export complet ide018/export de 00 h 05 min 45 s. Zéro erreur ou avertissement, faibles inclus, sur les exemples et le JSON. Dix TYPO comptés séparément. Voir [suivi](suivi.md) pour les résultats Gradle et UI.
