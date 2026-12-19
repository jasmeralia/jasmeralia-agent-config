## Updating installed global configuration

Do not edit installed global configuration files directly. Make changes in the
`jasmeralia-agent-config` repository: edit `global/10-general-global.md` for shared
guidance, or the corresponding agent overlay for tool-specific guidance. Make
the change on a feature branch and send it through a PR. After the PR is merged,
run `make install-global` on each host to install the updated configuration.
