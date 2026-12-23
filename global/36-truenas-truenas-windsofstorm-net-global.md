## TrueNAS (truenas.windsofstorm.net)

**Scope: home environment only.** Everything in this section -- `truenas-app`, the
TrueNAS SSH/OpenSearch debugging workflow, the container `pip install` caveat, the
Stash/`stash_box_index` gotcha, the `/mnt` find warning, `env_file` -- applies to
Morgan's home network (typhoon, and TrueNAS itself). It does **not** apply to gelfling
or rinling: those are AWS EC2 instances with no access to the home network's TrueNAS box
or its OpenSearch instance (per rincity-infra's own AGENTS.md: "TrueNAS and OpenSearch
are on a private home network and are not reachable from gelfling or rinling"). The zsh
config/aliases above are shared across all of these hosts, but that doesn't mean this
section's infrastructure-specific content travels with it -- don't assume `truenas-app`
or the OpenSearch query patterns below mean anything when working on gelfling/rinling.

### Manage cron jobs through middleware, never raw user crontabs

TrueNAS manages scheduled cron jobs in its middleware configuration database and
generates the active cron configuration from that state. Always use `midclt call
cronjob.query` to inspect or verify TrueNAS cron jobs, and use the `cronjob.create`,
`cronjob.update`, and `cronjob.delete` middleware methods to manage them. Never install
a job with `crontab` (including `sudo crontab -u root -`): raw user crontabs are not
stored in TrueNAS's configuration database and are lost when an OS upgrade replaces the
boot environment. A raw crontab may also be empty or stale, so it is never the source of
truth for TrueNAS scheduling.

### Use `truenas-app` for container management

Use the `truenas-app` wrapper (`~/bin/truenas-app` on the host, always in PATH) to
manage containers:

| Command | Purpose |
|---|---|
| `truenas-app classify <app>` | Verify it is a Compose YAML app (safe to touch) |
| `truenas-app list` | List all apps with types and current images |
| `truenas-app update-image <app> <svc> <image:tag>` | Bump one service's image |
| `truenas-app pull-latest <app> <svc>` | Pull current tag, redeploy only if digest changed |
| `truenas-app start <app>` | Start after update if left stopped |
| `truenas-app restart <app>` | Reload config changed on disk |

Do not use raw `docker run`, `docker restart`, or `docker start` by default. Morgan may
explicitly authorize these commands in the rare case that a stack is having issues and
`midclt` alone cannot resolve them. Do not ask for this authorization unless that
scenario has actually arisen; prefer supported middleware and wrappers otherwise.

For apps with `:latest` tags, use `pull-latest`. For pinned version tags, do not act
unless Morgan specifically and explicitly authorizes the change. Never silently switch a
pinned-tag app to `:latest`.

Only Compose YAML apps (`custom_app=true`, `metadata.name="custom-app"`) may be updated
without special instruction. Do not act on iX App wrappers or Catalog apps unless Morgan
specifically and explicitly authorizes it.

### Remote access to home-network services goes through nginx-proxy-manager

Morgan is frequently **not** on the same machine as typhoon/TrueNAS when working with
this agent -- do not assume `localhost:<port>` is reachable by Morgan just because it's
reachable from the shell you're running commands in. Morgan reaches locally-hosted
services (e.g. the live `kanna.service` on typhoon, port 3210) remotely through
**nginx-proxy-manager**, which runs as a TrueNAS catalog app
(`jc21/nginx-proxy-manager:2.15.1` -- confirmed via `truenas-app list`),
reverse-proxying into the home LAN.

**How to apply:** Before telling Morgan to open a `localhost`/`127.0.0.1` URL for
anything (a dev server, a one-off diagnostic UI, etc.), ask how they're currently
connected and whether the thing needs to be reachable the same way it usually is --
don't assume same-machine access. If a new local service needs to be reachable remotely
for Morgan to test it live, that likely means wiring up a temporary proxy host in
nginx-proxy-manager (or reusing the LAN path some other way) rather than just starting
the service and handing over a `localhost` link. This doesn't yet have API credentials
on file -- ask before making any nginx-proxy-manager changes.

**Why:** Told to open `localhost:5174` for a dev-server live test without ever having
asked whether Morgan was on typhoon at all. They were not, and pointed out this exact
fact -- home-network remote access via nginx-proxy-manager -- was already something that
should have been recorded and wasn't.

### Auto-update after merge, unless told otherwise

For a repo that's deployed on TrueNAS: once a PR for it has merged and the resulting
GitHub Actions run(s) have completed, update the corresponding app on TrueNAS
(`truenas-app pull-latest`/`update-image` as appropriate, per the table above) as the
default next step -- don't wait to be asked. Skip this only when explicitly instructed
not to (e.g. the user says to hold off, or the change isn't meant to go live yet).

### SSH access for direct container inspection

`ssh morgan@truenas.windsofstorm.net` works directly (key-based, no password prompt).
Use it -- plus `docker exec <container> ...` -- when a container's GraphQL/HTTP API
gives an unreliable or incomplete picture of its actual state (e.g. a "status" endpoint
reporting stale/cached info rather than checking the real process). Don't stop at
API-level checks if something doesn't add up; SSH in and check the container's actual
filesystem/process state directly.

### OpenSearch indexes all container logs -- use it (or SSH) to debug, don't guess

OpenSearch on TrueNAS indexes every container's stdout/stderr behind the stable write
alias `container-logs-write` (rollover-managed backing indices `container-logs-0*`,
30-day ISM retention policy `container-logs-30d`) at
`http://truenas.windsofstorm.net:9200` (plain HTTP, not HTTPS -- no auth required from
LAN). Query pattern:

```bash
curl -s "http://truenas.windsofstorm.net:9200/container-logs-write/_search" \
  -H "Content-Type: application/json" \
  -d '{"size":30,"query":{"term":{"container_name.keyword":"<container>"}},"sort":[{"@timestamp":{"order":"desc"}}],"_source":["@timestamp","log"]}'
```

**Note:** a literal index named `container-logs` (no `-write`, no numeric suffix) still
exists as a stale pre-rollover leftover, frozen with whatever it held before the alias
was introduced. Never query it directly -- it does not receive current writes.

See `~/git/jasmeralia.com-directus/AGENTS.md` ("Checking build logs" section) for the
fuller pattern used to monitor a specific build/deploy to completion.

**Caveat: not every container's internal process logs to stdout.** A background daemon
spawned by a plugin/subprocess inside a container (e.g. a Stash plugin's own scheduler
daemon) may write to its own log file under `/tmp` or elsewhere in that container's
filesystem instead -- `container-logs-write` will show zero hits even though the process
has been logging extensively. If a `container-logs-write` search for an expected term
comes back empty, don't conclude "nothing happened" -- SSH in and search the container's
filesystem directly (`docker exec <container> find / -iname '*<term>*'`) before ruling
it out.

OpenSearch Dashboards (OSD) UI: https://opensearch.jasmer.tools/ (LAN only, v2.19.2 as
of 2026-07, uses the "Data Explorer" Discover app at `/app/data-explorer/discover`, not
the classic `/app/discover`).

**Creating a new OpenSearch index does NOT make it appear in OSD's Discover
index-pattern dropdown.** That dropdown is populated from a separate OSD saved-object
type (`index-pattern`), not from the raw list of indices in the cluster. After creating
any new index meant to be browsed in OSD, also register it:

```bash
curl -s -X POST "https://opensearch.jasmer.tools/api/saved_objects/index-pattern" \
  -H "Content-Type: application/json" -H "osd-xsrf: true" \
  -d '{"attributes": {"title": "<index-name>", "timeFieldName": "<date-field>"}}'
```

Check existing patterns first with `GET
/api/saved_objects/_find?type=index-pattern&per_page=100` to avoid duplicates.

### Container-level `pip install` fixes are not persistent

A Python package installed via `docker exec <container> pip install <pkg>` (often needs
`--break-system-packages` due to PEP 668 in these images -- acceptable here since each
container is single-purpose, not a shared system Python) fixes things for the
container's current lifetime only. It is silently lost on the next image pull/recreate
(`truenas-app pull-latest`, a `:latest` tag update, or any container recreation). If a
plugin or script inside a TrueNAS container depends on a package that isn't declared in
that plugin's own manifest (e.g. a Stash plugin's YAML has no `requirements` field for
it), flag this as a standing risk to the user rather than treating a live `pip install`
as a permanent fix -- it will need to be redone after the container is ever recreated,
and there's currently no persistence mechanism wired up for it.

### Stash: `stash_box_index: 0` is silently treated as unset

When configuring a `ScraperSourceInput` (e.g. via `configureDefaults`'s
`identify.sources`, or any `metadataIdentify` call) to point at a stash-box connection,
do not use `stash_box_index` when the target is the first configured stash-box (index
`0`) -- it gets treated as falsy/unset somewhere in the identify path and the job fails
instantly with `"invalid request input: stash_box_index or stash_box_endpoint or
scraper_id must be set"`, even though the config value is confirmed persisted via a
fresh query. Use `stash_box_endpoint` (the literal URL, e.g.
`"https://stashdb.org/graphql"`) instead -- confirmed working end-to-end (real StashDB
match logged) where the index form failed every time regardless of what else was passed
alongside it.

### Limit recursive traversal of `/mnt` pools

These are ZFS pools with terabytes of data across thousands of datasets. Avoid recursive
scans rooted at `/mnt` or `/mnt/myzmirror`, including `find`, `rg`, `grep`, `du`, and
similar tools. Use a specific path where possible. If an exploratory listing rooted at
either pool is necessary, cap its depth at 2; never traverse deeper. Ask Morgan if the
safe scope is unclear.

To find a container's config/data paths, use `midclt call app.config '"<app-name>"'` and
inspect the `services.<svc>.volumes` list.

### `env_file` is not supported in TrueNAS Docker Compose

Do not use the `env_file` directive in Compose files targeting TrueNAS. Instead, either
use `environment:` with individual key=value pairs, or bind-mount a `.env` file as a
volume at a known path (e.g. `/app/.env`) and configure the app to load it at startup.
For the latter approach, prefer libraries that transparently support both real
environment variables and a `.env` file -- e.g. `pydantic-settings` or `python-dotenv`
for Python, `dotenv` for Node.js -- so the same image works in both local dev (with a
`.env` file) and TrueNAS (with the bind-mount).
