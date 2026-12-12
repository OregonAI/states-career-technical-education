# MCP server for the states-career-technical-education corpus (HTTP transport).
#
#   docker build -t states-career-technical-education-mcp .
#   docker run -p 8000:8000 states-career-technical-education-mcp
#
# The mirrored corpus is baked in at build time; rebuild the image to pick up new commits.
#
# BUILD FROM A SHALLOW CLONE, not your working tree. `.git` cannot be excluded: it is a
# RUNTIME dependency, because the FTS cache key is `git rev-parse HEAD` plus a hash of
# `git status --porcelain`, and corpus_overview() shells out to `git log -1`. A depth-1
# clone keeps git working and the image small:
#
#   git clone --depth 1 --branch main https://github.com/OregonAI/states-career-technical-education build/
#   docker build -t states-career-technical-education-mcp build/
#
# THIS IS A DOCUMENT CORPUS: the server calls no upstream API (corpus.yml lists no sibling
# corpus) and reads no snapshot. `.dockerignore` keeps the raw sources (_meta/snapshots,
# 1,313 MB) out of the image, and its header records why that is safe (read from the toolkit's
# mcp code, and exercised by tests/test_image.py). The semantic-search vectors are
# bind-mounted by platform-deploy at /repo/_meta/embeddings and are not part of the image
# either.
#
# `COPY . .` does not consult .gitignore, and .dockerignore is the only thing standing between
# a working tree that has run an ingest and the snapshot directory: build from a clone.
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git && \
    rm -rf /var/lib/apt/lists/*
WORKDIR /repo
# Deps BEFORE content: a content-only change must not re-run pip.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# Pre-build the FTS index so the first request is instant, and fail the BUILD if content is
# missing rather than shipping an image that starts fine and answers nothing.
# ...AND smoke-test what the container actually RUNS: the CMD runs `server` via the
# console script, so the build imports that module and resolves that entry point, not
# just the framework (platform-deploy#2: an image once built green and crash-looped
# because mcp 2.0.0 broke `server` while `framework` imported fine).
RUN python3 -c "\
from corpus_toolkit import config as config_mod; \
from corpus_toolkit.mcp.framework import CorpusFramework; \
CorpusFramework(config_mod.load('_meta/corpus.yml')).ensure_index()" \
 && python3 -c "import corpus_toolkit.mcp.server" \
 && corpus-mcp-serve --help >/dev/null
# Document floor for `GET <path>/healthz` (corpus-toolkit#228): below it the server reports
# unhealthy and a new image is not rolled out. 1,812 documents when this was set; the floor
# sits below that so a state's removal does not trip it. When a change adds or removes
# documents on purpose, move the floor in the same PR.
ENV MIN_DOCS=1600

EXPOSE 8000

# --path and --public-hostname both matter behind the tunnel and are easy to omit:
#   * A Cloudflare Tunnel matches on path but does NOT strip it. Routing
#     /states-career-technical-education here forwards the whole path, so the server must
#     mount at that same prefix or every request 404s.
#   * Without --public-hostname the SDK's DNS-rebinding guard rejects the forwarded Host
#     header with 421 Invalid Host header.
# Override either at `docker run` for a different hostname or a dedicated-host
# deployment (in which case pass --path /mcp).
CMD ["corpus-mcp-serve", "--config", "_meta/corpus.yml", "--http", \
     "--host", "0.0.0.0", "--port", "8000", \
     "--path", "/states-career-technical-education/mcp", \
     "--public-hostname", "oregonai.morficflux.com"]
