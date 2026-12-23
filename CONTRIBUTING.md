# Contributing to IA Cockpit

## Java environment

Use JDK 25 for the Gradle wrapper, compilation, tests and inspections. Set both the project SDK and Gradle JVM to JDK 25. Check the launcher and daemon with `./gradlew --version` or `.\gradlew.bat --version` on Windows.

## Code and commits

Use English for identifiers, comments, docstrings, test names and descriptions, diagnostics, log messages, scripts, migrations and code examples. Preserve existing wire values, user data and localized resources. Regenerate generated sources from their inputs. Keep translations and user documentation in their intended language.

Write the entire commit message in English, including the subject, optional body and any explanatory footer text. Use a concise imperative Conventional Commit subject without a final period. End each commit with one three-digit story reference.

```text
feat(ui): preserve action drafts after a conflict

Keep the user's edits until they confirm the new revision.

Refs: 001
```

Choose a type that describes the change (`feat`, `fix`, `chore`, `docs`, `refactor`, `test`, `build`, `ci` or `perf`). Use a scope when it clarifies the change. Split changes belonging to different stories. Review the staged diff and message before committing.

## Functional documentation

For each completed story with a user-visible change, update its guide in `docs/functional/<id>.md` and its entry under **À paraître** in [CHANGELOG.md](CHANGELOG.md). Use the [story-docs workflow](.agents/skills/story-docs/SKILL.md). Explain what users can do, what changes for them and any steps they must take. Keep technical implementation details in the engineering guide. Review both documents with the implementation and include them in the delivery diff. A completed story does not imply a release.
