## Memory vs. shared agent instructions

Put repo-specific facts, conventions, and workflow guidance in that repo's `AGENTS.md` or `CLAUDE.md`. Put general cross-project knowledge and behavior guidance for agents or services in the shared global instruction files, so it applies across repositories and providers. This guidance applies to all agents; Morgan commonly works with Codex, Claude, and Cursor.

Use private per-tool memory only for information specific to that tool, when the repo has no shared instruction file, when Morgan explicitly asks you to remember something, or when the project is a fork Morgan does not maintain. Do not edit a fork's documentation unless the change is part of an active PR there, and never put Morgan-specific environment or infrastructure details in a fork's docs.

Before saving a fact, decide where it applies. Repo-specific workflow goes in that repo's instructions; general agent or service behavior goes in these tracked global instructions; private memory is for the exceptions above.
