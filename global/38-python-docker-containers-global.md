## Python Docker containers

Always set `PYTHONUNBUFFERED=1` in the Dockerfile for Python container projects (and in
the `docker-compose.yml` environment section). Without it, Python buffers stdout/stderr
and logs don't appear in real time in Dozzle.
