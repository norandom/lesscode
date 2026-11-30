# report-set task 7.4: a Chromium to print with, and poppler to read the PDFs of both systems.
# Taken from the prototype gate (R200, D:\BuildArtifacts\lesscode\report-set\linux\Dockerfile).
# Removed with `docker compose down --rmi local` when the run is recorded.
FROM debian:bookworm-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends chromium poppler-utils fonts-dejavu-core procps \
 && rm -rf /var/lib/apt/lists/*
# Chromium's sandbox does not start as root in a container ("Running as root without --no-sandbox
# is not supported"). Debian's launcher reads its switches from /etc/chromium.d, not from the
# environment. The tool gives no such switch itself.
RUN echo 'export CHROMIUM_FLAGS="$CHROMIUM_FLAGS --no-sandbox"' > /etc/chromium.d/no-sandbox
