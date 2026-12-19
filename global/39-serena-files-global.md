## Serena files

`.serena/` files (`.serena/.gitignore`, `.serena/project.yml`, etc.) are intentionally tracked in version control. When committing anything else and `.serena/` changes are present in `git status`, include them in that commit rather than unstaging or skipping them. Don't open a PR/branch/commit cycle solely to land a `.serena/` bump on its own -- it's not worth a dedicated PR. If uncommitted `.serena/` changes block a branch switch, it's fine to reset just those files (`git checkout -- .serena/` or equivalent) to unblock the switch.
