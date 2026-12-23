# Tâche 058 — ouverte

Sur a9341fc, t58 (fix_outillage), i58 (qa_increment), v58 (qa_statique). Trois diagnostics faibles sur getState dans task-002-examples-done.http aux lignes 13, 14 et 35. L’inspection à la volée de la copie détecte unknownMethod puis accepte valueOf. Le remplacement de la méthode seule laisserait un guillemet de trop. Deux exécutions de `python build/validation/t58c012/probe.py` code 0. Voir ide.json, reference.json et result.log. L’exemple historique reste inchangé et signalé. Aucune requête, copie retirée. Pas d’export global sur la variante. [Build](suivi.md) code 0.

Sur une copie, conserver le format des deux en-têtes existants. Avant le POST réussi et le PATCH réussi, vider les variables destinées à être remplacées dans le gestionnaire. Pour le gestionnaire du POST, conserver aussi project_id et enregistrer stale_project_revision avec les guillemets. Pour celui du PATCH, conserver la valeur obsolète. La lecture commune est la suivante.

```javascript
client.global.clear("project_revision");
const revision = response.headers.valueOf("ETag");
if (!revision || !/^"[0-9]+"$/.test(revision)) throw new Error("Missing or invalid ETag");
client.global.set("project_revision", revision.slice(1, -1));
```

La référence synthétique produit `"12"` pour le premier PATCH, `"13"` pour la nouvelle révision et `"12"` pour le conflit, et refuse l’absence d’ETag dans les deux gestionnaires. La ligne supplémentaire du POST est `client.global.set("stale_project_revision", revision);` après validation.
