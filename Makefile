LUMA_DIR ?= luma
SITE_HOST ?= miyabidell
SITE_DIR ?= /var/www/luma
PYTHON ?= python3
WRANGLER ?= wrangler

.PHONY: site check serve site-deploy cloudflare-deploy
site:
	$(PYTHON) build.py "$(LUMA_DIR)"

check: site
	$(PYTHON) check.py

serve: check
	$(PYTHON) -m http.server --bind 127.0.0.1 --directory build/site 8000

site-deploy: check
	@test -n "$(SITE_HOST)" && test -n "$(SITE_DIR)" && test "$(SITE_DIR)" != /
	rsync -rc --delete-delay build/site/ "$(SITE_HOST):$(SITE_DIR)/"

cloudflare-deploy: check
	$(WRANGLER) deploy --env=""
	$(WRANGLER) deploy --env=www
