# Luma website

Source for [luma-lang.org](https://luma-lang.org/). The HTML, styles, scripts and fonts live in `public/`. The `luma` submodule pins the compiler version used for the language reference.

## Build and preview

Install Git, Make and Python 3.9 or later.

```sh
git clone --recurse-submodules https://github.com/luma-lang/website.git
cd website
make check
make serve
```

Open [localhost:8000](http://127.0.0.1:8000/). The build writes to `build/site/`. The link checker runs offline. After pulling a change to the compiler pin, run `git submodule update --init`.

## Update the language reference

Edit the reference in [luma/docs/ai](https://github.com/luma-lang/luma/tree/main/docs/ai). For a local preview run `make check LUMA_DIR=../luma`. To publish a new version, fetch the compiler commit in the submodule, check it out, run `make check`, then commit the updated `luma` pointer along with the site changes.

## Deploy

### Cloudflare Workers

The `luma-website` Worker serves `build/site/` at `https://luma-lang.org`. The `www` environment publishes a second Worker, `luma-website-www`. It redirects `www` and [plain HTTP requests](https://developers.cloudflare.com/workers/configuration/routing/routes/) to the same path and query on the HTTPS site. Both use [static assets](https://developers.cloudflare.com/workers/static-assets/). Keep `www/_redirects` separate from the main site to avoid a redirect loop.

With Wrangler 4 installed, check both configurations locally.

```sh
make check
wrangler deploy --env="" --dry-run
wrangler deploy --env=www --dry-run
```

To publish, sign in to the account with the active `luma-lang.org` zone and run `make cloudflare-deploy`. If you have multiple accounts, set `CLOUDFLARE_ACCOUNT_ID` to the ID of the account that owns the zone. Cloudflare manages DNS and certificates for both [custom domains](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/). Check HTTPS on the home page, `/learn/get-started/`, and `/llms-full.txt` before redirecting the old host, `luma.mindhas403.dev`. Preserve the path and query on that redirect too.

### SSH

Maintainers with SSH access can run `make site-deploy SITE_HOST=user@host SITE_DIR=/path/to/site`. This checks the build and mirrors the output with rsync, removing obsolete files in the destination. Use a directory dedicated to the site.
