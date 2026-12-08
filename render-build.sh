#!/usr/bin/env bash
# Render build: the built site (HTML + images) is stored as base64 chunks in bundle/
# because it was pushed through the GitHub API as text. Reassemble and extract into ./site
set -e
rm -rf site
cat bundle/site.tgz.b64.* | base64 -d | tar xz
echo "extracted $(find site -type f | wc -l) files"
