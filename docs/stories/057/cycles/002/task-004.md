# 004 — B03

b10e1de local. Python 3.13.7, JDK 25.0.5.1. a204 fix_outillage 12 h 05 à 12 h 07, i204 qa_increment et r204 qa_robustesse jusqu’à 12 h 09. Modèles non exposés, aucune substitution. Avant build/057/a204, faux pass dans les deux modes avec -k inconsistent code 1. Après, les mêmes octets servent au jeton et au classement, quatre sous-cas verts confirmés indépendamment. Les entrées restent en mémoire, une écriture ultérieure reste possible. Revue favorable.

python -B -m unittest discover -s tools -p test_validation_summary.py puis python -B tools/workflow.py --story 057 puis python -B -m unittest discover -s tools et python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts, codes 0, 10 / 38 / 15 tests, 19 skills et 37 profils. Accès élevé aux temporaires Windows. Empreintes après correction.
25BF43E479500161E83A79261D9AD4CCE1D8A13AE06CC51F0FDC18AAC8FF511E test_validation_summary.py
27072265BA305E8DF534D2B6B16E7E71DDB85C0FA7EB7A6651970E73FD433FF8 validation_summary.py
