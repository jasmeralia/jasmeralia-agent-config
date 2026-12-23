## Host identification, remote commands, and apt installs

Before running a remote command or installing an apt package, run `hostname -s` and
confirm the current host. Run commands locally when the target is the current host; use
SSH only for a different host, and skip the current host when iterating over a host
list.

Apt installs from repositories already configured on the current host are allowed
without asking only when `hostname -s` returns exactly `typhoon` or `rinling`.

- **TrueNAS and Orion:** apt installs are categorically denied.
- **Gelfling:** apt installs require Morgan's explicit authorization.
- **Every other or unrecognized host:** apt installs are denied.

This does not authorize adding repositories, downloading standalone packages from third
parties, or swapping trust-sensitive dependencies.
