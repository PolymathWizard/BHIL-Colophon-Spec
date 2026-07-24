.PHONY: help install test lint fmt validate route docs serve build clean package

REPO := BHIL-Colophon-Spec

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

install:  ## Install the package with dev + docs extras
	python3 -m pip install -e ".[dev,docs]"

test:  ## Run the conformance test suite
	python3 -m pytest

lint:  ## Lint Python and Markdown
	python3 -m ruff check src tests
	@command -v markdownlint >/dev/null 2>&1 && markdownlint '**/*.md' --ignore site || echo "markdownlint not installed - skipping"

fmt:  ## Auto-fix Python lint findings
	python3 -m ruff check --fix src tests

validate:  ## Validate every example artifact against the spec
	python3 -m bhil_colophon.cli validate examples/*.md --grants examples/frontmatter-grant.yml

route:  ## Dry-run the reference router over the LOCUS example
	python3 -m bhil_colophon.cli route examples/run-colophon-locus-brief.md \
		--grants examples/frontmatter-grant.yml --dry-run

docs:  ## Build the MkDocs site
	mkdocs build --strict

serve:  ## Serve docs locally at http://127.0.0.1:8000
	mkdocs serve

package:  ## Produce a distributable tarball, excluding client engagements
	tar --exclude='engagements/[!.]*' --exclude='.git' --exclude='site' \
		--exclude='__pycache__' --exclude='*.egg-info' \
		-czf ../$(REPO).tar.gz -C .. $(REPO)
	@echo "Wrote ../$(REPO).tar.gz"

clean:  ## Remove build and cache artifacts
	rm -rf site build dist *.egg-info .pytest_cache .ruff_cache
	find . -name __pycache__ -type d -exec rm -rf {} +
