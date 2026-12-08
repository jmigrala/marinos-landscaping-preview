# Marino's Landscaping — website preview

Static site for Marino's Landscaping (Pennsville, NJ). Built by `src/build.py` from `src/content.py`.

- **Preview mode (default):** every page has `<meta name="robots" content="noindex,nofollow">`, robots.txt disallows everything, and a small "Preview" banner shows.
- **Launch:** run `PREVIEW=0 python3 src/build.py` (single flag in `src/build.py`), then deploy. Canonicals, Open Graph, sitemap.xml and llms.txt already point to https://marinoslandscapingnj.com.
- The built site (HTML + images) is stored in `bundle/` as base64 chunks of a tar.gz, because it was pushed through the GitHub API as text. `render-build.sh` reassembles it at deploy time. To rebuild locally: `python3 src/build.py`, then `tar czf - site | base64 -w0 | split -b 2600000 -d -a 2 - bundle/site.tgz.b64.`

Render static site: build command `bash render-build.sh`, publish directory `site`.

Do not point the marinoslandscapingnj.com domain here until the owner approves the switch from his current site.
