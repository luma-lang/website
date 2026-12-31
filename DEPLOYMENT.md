# Deploying luma-lang.org

## Cloudflare Workers

The `luma-website` Worker serves `build/site/` at [luma-lang.org](https://luma-lang.org/).
The `www` environment publishes `luma-website-www`, which redirects `www` and
[plain HTTP requests](https://developers.cloudflare.com/workers/configuration/routing/routes/)
to the same path and query on the HTTPS site. Keep [www/_redirects](www/_redirects)
out of the main site's [static assets](https://developers.cloudflare.com/workers/static-assets/)
to avoid a redirect loop.

With Wrangler 4 installed, check both configurations locally.

```sh
make check
wrangler deploy --env="" --dry-run
wrangler deploy --env=www --dry-run
```

To publish, sign in to the account that owns the active `luma-lang.org` zone
and run `make cloudflare-deploy`. If you have multiple accounts, set
`CLOUDFLARE_ACCOUNT_ID` to that account's ID. Cloudflare manages DNS and
certificates for both [custom domains](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/).

Check HTTPS on the home page, `/learn/get-started/` and `/llms-full.txt` before
redirecting the old host, `luma.mindhas403.dev`. Preserve the path and query
on that redirect too.

## SSH

Use a directory dedicated to the site. The deployment runs `make check` and
mirrors the output with rsync, deleting obsolete files in the destination.

```sh
make site-deploy SITE_HOST=user@host SITE_DIR=/path/to/site
```
