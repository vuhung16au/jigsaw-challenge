CF_PROJECT ?= jigsaw-challenge
PYTHON ?= python3
VENV_PYTHON := $(shell if [ -x ../.venv/bin/python ]; then echo ../.venv/bin/python; else echo $(PYTHON); fi)
PORT ?= 8788

.PHONY: help site preview deploy video validate clean

help:
	@echo "Targets:"
	@echo "  make site      Build static Cloudflare Pages leaderboard into dist/"
	@echo "  make preview   Build and serve dist/ locally at http://127.0.0.1:$(PORT)"
	@echo "  make deploy    Build dist/ and deploy to Cloudflare Pages (CF_PROJECT=$(CF_PROJECT))"
	@echo "  make video     Render 16:9 Uluru Track A vs Track B MP4 video"
	@echo "  make validate  Validate all submissions against puzzle.json schemas"
	@echo "  make clean     Remove generated dist/ build output"

site:
	$(PYTHON) scripts/build_site.py --out dist

preview: site
	@echo "Serving dist/ at http://127.0.0.1:$(PORT)"
	$(PYTHON) -m http.server $(PORT) --bind 127.0.0.1 --directory dist

deploy: site
	npx --yes wrangler@latest pages deploy dist --project-name $(CF_PROJECT)

video:
	$(VENV_PYTHON) scripts/render_uluru_video.py --out renders/uluru-track-a-vs-b.mp4

validate:
	@for sub in submissions/*/*/*; do \
		[ -d "$$sub" ] || continue; \
		puzzle=$$(basename $$(dirname "$$sub")); \
		$(PYTHON) scripts/validate_submission.py "$$sub" "puzzles/$$puzzle/puzzle.json" || exit 1; \
	done

clean:
	rm -rf dist
