# Deploying luma-lang.org

## Automatic deployment

Every push to `luma-lang/website` on `main`, including a merged pull request,
runs the [website workflow](.github/workflows/site.yml). For a push with
multiple commits, GitHub builds the tip of that push. The reference uses the
compiler revision pinned in the `luma` submodule.

After the site, JavaScript and reference checks pass, the deploy job downloads
the checked files and validates both Worker configurations with Wrangler.
It publishes the site first and the redirects second. Both versions record
the website commit. Pull requests cannot publish.

The GitHub `production` environment allows only the `main` branch. Keep
`CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN` in its environment secrets.
Use the [Cloudflare Workers deployment token instructions](https://developers.cloudflare.com/workers/ci-cd/external-cicd/github-actions/)
and scope the token to the site's account and zone.

To retry a failed deployment, rerun the failed job on the latest `main`
commit in [Actions](https://github.com/luma-lang/website/actions/workflows/site.yml).
If the seven-day artifact has expired, rerun all jobs on that commit.
To roll back, revert the website change on `main`.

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

To publish manually, sign in to the account that owns the active `luma-lang.org` zone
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
