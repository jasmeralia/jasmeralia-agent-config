## Trust-sensitive dependency swaps require due diligence and explicit sign-off

Never swap the source of a bundled/pinned binary or trust-sensitive external dependency
(a static ffmpeg build, a packaging tool download, a base image, etc.) without both
doing real due diligence on the new source and getting explicit user authorization first
-- even when the swap is in service of fixing a legitimate bug.

**Why:** While fixing a real bug (StormFuse's bundled AppImage ffmpeg build had no NVENC
support at all), I swapped to a different third-party static-build provider and verified
the *artifact* thoroughly (hash, functionality, glibc requirements) but never checked
whether the *provider* itself was reputable, or asked before making the swap. It turned
out fine on inspection -- the replacement was in fact the one source ffmpeg.org's own
download page links to -- but that was luck, not process. Verifying the artifact is not
the same as verifying the source.

**How to apply:** Before repointing a pin at a new provider: (1) check whether the
upstream project itself endorses/links that source, or find some other real trust signal
(established reputation, transparent/reproducible build process, etc.) -- don't just
eyeball a GitHub repo and move on; (2) present that reasoning to the user and get a
go-ahead *before* changing the pin, not after. This applies even under time pressure or
when the fix is otherwise clearly correct.
