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

Maintainers with SSH access can run `make site-deploy SITE_HOST=user@host SITE_DIR=/path/to/site`. This checks the build and mirrors the output with rsync, removing obsolete files in the destination. Use a directory dedicated to the site.

The build sets canonical URLs for `https://luma-lang.org`. Keep the previous host serving the site until HTTPS works on the new domain, including nested pages and the reference files. Then redirect requests from `luma.mindhas403.dev` and `www.luma-lang.org` to the same path and query on `luma-lang.org`.
