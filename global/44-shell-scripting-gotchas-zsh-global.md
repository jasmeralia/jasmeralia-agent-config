## Shell scripting gotchas (zsh)

The shared zsh configuration is used on Typhoon, TrueNAS, rinling, and gelfling. A
current hook blocks bare `rm`, `mv`, `cp`, and `htop` commands, and assignments to a
variable named `status`; those cases are enforced by the hook. Two uncovered cases
remain:

- `rake`, `brake`, and `bin/rake` use a `noglob` alias. Use `command rake` if an
  argument needs shell-side wildcard expansion.
- Use `shellcheck` to validate shell
  scripts, not `bash -n`, which only checks syntax. Run `shellcheck <script>` after
  editing a shell script.
