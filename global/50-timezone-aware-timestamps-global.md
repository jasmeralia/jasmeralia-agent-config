## Compare timestamps only after checking their timezones

Before using timestamps to infer ordering, gaps, causality, or duration, identify each
source's timezone and timestamp semantics. Distinguish UTC, host-local time, and values
with explicit offsets. Check the host timezone and the command or service's timestamp
settings when needed; do not label output UTC unless the source establishes that.

Commands such as `uptime -s` may report host-local time. Check the host timezone with
`timedatectl` where available; `date +%Z` and `date +%z` can confirm the current zone
abbreviation and offset. For journal output, inspect the command options and journal
timestamp settings to determine whether displayed times are local or UTC.

Convert all timestamps to a common timezone, preferably UTC, before comparing them. Use
the IANA timezone database and the event date rather than applying a fixed offset.
`America/Los_Angeles` observes PST (UTC-8) and PDT (UTC-7), depending on the date. An
apparent 7- or 8-hour gap between local time and UTC should prompt a timezone check
before concluding that events are separated by hours.

Before presenting timestamps to Morgan, convert every timestamp to
`America/Los_Angeles`, using the event date to apply PST or PDT correctly. Do not show
UTC as the only timestamp; include it alongside the local time only when it helps
explain a comparison.

For example, `2026-12-17 23:00 America/Los_Angeles` is `2026-12-18 07:00 UTC` because
that December date is in PST. Comparing those timestamps without converting zones would
create a false eight-hour gap.
