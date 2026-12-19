## Updating installed global configuration

Do not edit installed global configuration files directly. Make changes in the
`jasmeralia-agent-config` repository: edit the applicable numbered `*-global.md` topic file for shared
guidance, or the corresponding agent overlay for tool-specific guidance. Make
follow the repository-appropriate Git workflow in `30-git-workflow-global.md`. After the change is merged or pushed according to that workflow,
run `make install-global` on each host to install the updated configuration.
