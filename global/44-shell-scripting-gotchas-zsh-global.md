## Shell scripting gotchas (zsh)

This zsh config (oh-my-zsh, plugins, aliases) is periodically copied from Morgan's
local machine to TrueNAS, rinling, and gelfling as well -- these gotchas apply
wherever that shared config is active, not just the local machine. Reviewed the full
`alias` output plus `type` for every commonly-used command name on 2026-07-26; the
entries below are the ones that redefine a real command name with behavior that could
silently surprise an agent (hang waiting for input, unexpected privilege escalation,
etc.), as opposed to the many `git`/`vagrant`/`gem`/`nmap`/etc. two-letter shortcut
aliases (`gst`, `vup`, `gein`, ...) that are harmless since nothing would make an agent
type them in the first place.

- **`rm`, `mv`, and `cp` are all aliased to their `-i` (interactive confirm) form.** A
  plain `rm somefile` / `mv a b` / `cp a b` run non-interactively can hang waiting for a
  y/n that never arrives -- this has already caused real problems for both `rm` and `mv`
  in practice. Use `command rm` / `command mv` / `command cp` to bypass the alias, same
  pattern as `command tmux` below.
- **`htop` is aliased to `sudo /usr/bin/htop`.** Running plain `htop` triggers an
  implicit privilege escalation -- either a sudo password prompt (hangs non-interactively,
  same failure mode as the `-i` aliases above) or silent root execution if passwordless
  sudo is configured. Use `command htop` if root isn't actually wanted/needed.
- **`rake` (and `brake`, `bin/rake`) are aliased with a `noglob` prefix**, disabling zsh
  glob expansion for that command's arguments. Only matters in Ruby-project contexts, but
  if a `rake` invocation ever needs shell-side wildcard expansion of an argument, this
  alias means it won't happen -- the literal unexpanded pattern gets passed through
  instead. Use `command rake` to bypass if that's actually needed.
- **Never assign to a shell variable named `status` in zsh.** zsh reserves `status` as
  a read-only alias for `$?`, so an assignment such as `status=$(some-command)` fails
  immediately with `read-only variable: status`. Use `job_status` or another specific
  name instead.
- **Use `shellcheck` to validate shell scripts, not `bash -n`.** `bash -n` only checks syntax (parses without executing) and misses real bugs -- unquoted expansions, misused builtins, unreachable code, etc. Run `shellcheck <script>` after editing any shell script.
