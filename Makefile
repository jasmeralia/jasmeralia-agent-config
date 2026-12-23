.PHONY: all lint lint-shell lint-python lint-json lint-yaml validate test install-notify \
	install-new-jas-git-repo-skill install-global

PLUGINS := $(wildcard plugins/*)
VENV := .venv
RUFF := $(VENV)/bin/ruff
YAMLLINT := $(VENV)/bin/yamllint

all: lint

lint: lint-shell lint-python lint-json lint-yaml

# Pinned-version venv for ruff/yamllint, so `make lint` gives the same result
# locally and in CI regardless of whatever ruff/yamllint happen to already be
# on PATH. Re-installs only when requirements-dev.txt changes.
$(VENV)/.installed: requirements-dev.txt
	python3 -m venv $(VENV)
	$(VENV)/bin/pip install -q -r requirements-dev.txt
	touch $(VENV)/.installed

lint-shell:
	@echo "== shellcheck =="
	@find plugins -name '*.sh' -print0 | xargs -0 -r shellcheck

lint-python: $(VENV)/.installed
	@echo "== ruff check =="
	@$(RUFF) check plugins skills

lint-json:
	@echo "== JSON syntax =="
	@find . \( -path ./.git -o -path ./.serena -o -path ./$(VENV) -o -path '*/node_modules' \) -prune -o -name '*.json' -print0 \
		| xargs -0 -r -n1 sh -c 'jq empty "$$1" || (echo "invalid JSON: $$1" && exit 1)' _

lint-yaml: $(VENV)/.installed
	@echo "== yamllint (excludes .serena, which is Serena's own generated config) =="
	@yaml_files=$$(find . \( -path ./.git -o -path ./.serena -o -path ./$(VENV) -o -path '*/node_modules' \) -prune -o \( -name '*.yml' -o -name '*.yaml' \) -print); \
	if [ -z "$$yaml_files" ]; then \
		echo "no YAML files yet - nothing to lint"; \
	else \
		echo "$$yaml_files" | xargs $(YAMLLINT); \
	fi

validate:
	@for p in $(PLUGINS); do \
		echo "== claude plugin validate $$p =="; \
		claude plugin validate "$$p" || exit 1; \
	done

test:
	python3 -m unittest discover -s skills/notify-jas/scripts -p 'test_*.py'

install-global:
	./scripts/install-global-config.sh

# Copies (not links into the working tree) so a branch switch cannot break
# alerting. Refuses to write through or over anything it would not have created.
NOTIFY_SKILL_DIRS := "$(HOME)/.agents/skills/notify-jas" "$(HOME)/.claude/skills/notify-jas"

install-notify:
	@for dir in $(NOTIFY_SKILL_DIRS); do \
		if [ -L "$$dir" ]; then echo "refusing to install through symlink: $$dir" >&2; exit 1; fi; \
	done
	@command="$(HOME)/.local/bin/notify-jas"; \
		if [ -e "$$command" ] && [ ! -L "$$command" ]; then echo "refusing to replace non-symlink: $$command" >&2; exit 1; fi
	install -D -m 755 skills/notify-jas/scripts/notify_jas.py "$(HOME)/.local/share/notify-jas/notify-jas"
	mkdir -p "$(HOME)/.local/bin"
	ln -sfn "$(HOME)/.local/share/notify-jas/notify-jas" "$(HOME)/.local/bin/notify-jas"
	@for dir in $(NOTIFY_SKILL_DIRS); do \
		install -D -m 644 skills/notify-jas/SKILL.md "$$dir/SKILL.md" && \
		install -D -m 755 skills/notify-jas/scripts/notify_jas.py "$$dir/scripts/notify_jas.py" || exit 1; \
		echo "installed skill: $$dir"; \
	done

# Copies the skill and its templates for Claude (.claude) and Codex/Cursor (.agents).
NEW_JAS_GIT_REPO_SKILL := skills/new-jas-git-repo
NEW_JAS_GIT_REPO_SKILL_DIRS := "$(HOME)/.agents/skills/new-jas-git-repo" \
	"$(HOME)/.claude/skills/new-jas-git-repo"

install-new-jas-git-repo-skill:
	@for dir in $(NEW_JAS_GIT_REPO_SKILL_DIRS); do \
		if [ -L "$$dir" ] || [ -L "$$dir/references" ]; then \
			echo "refusing to install through symlink: $$dir" >&2; exit 1; \
		fi; \
	done
	@for dir in $(NEW_JAS_GIT_REPO_SKILL_DIRS); do \
		install -D -m 644 $(NEW_JAS_GIT_REPO_SKILL)/SKILL.md "$$dir/SKILL.md" && \
		install -m 644 -D -t "$$dir/references" $(NEW_JAS_GIT_REPO_SKILL)/references/* || exit 1; \
		echo "installed skill: $$dir"; \
	done
