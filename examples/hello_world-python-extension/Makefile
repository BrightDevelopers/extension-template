.DEFAULT_GOAL := help

EXTENSION_NAME := hello_python
INSTALL_DIR    := install
PYTHON_DIR     := $(INSTALL_DIR)/python
SITE_DIR       := $(INSTALL_DIR)/site-packages
COMMON_SCRIPTS := ../common-scripts

# A relocatable CPython build for BrightSign (ARM64 Linux, glibc), from python-build-standalone.
# It is bundled inside the squashfs image because the player has no system Python. It also carries its
# own SQLite, which matters: the player's system SQLite is 3.26 and Django 5.2 needs 3.31 or newer.
PYTHON_VERSION := 3.12.16
PYTHON_RELEASE := 20261201
PYTHON_FILE    := cpython-$(PYTHON_VERSION)+$(PYTHON_RELEASE)-aarch64-unknown-linux-gnu-install_only.tar.gz
PYTHON_URL     := https://github.com/astral-sh/python-build-standalone/releases/download/$(PYTHON_RELEASE)/$(PYTHON_FILE)

.PHONY: help download-python deps package test-local clean

help: ## Print available targets
	@grep -E '^[a-zA-Z_-]+:.*##' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*##"}; {printf "  %-16s %s\n", $$1, $$2}'

download-python: ## Download CPython for linux/aarch64 into install/python/
	@if [ -d "$(PYTHON_DIR)" ]; then \
		echo "Python already present at $(PYTHON_DIR), skipping download."; \
	else \
		echo "Downloading CPython $(PYTHON_VERSION) for linux/aarch64..."; \
		mkdir -p $(PYTHON_DIR); \
		curl -fsSL -o /tmp/python.tar.gz "$(PYTHON_URL)" || \
			{ echo "ERROR: Python download failed. Check network access."; exit 1; }; \
		tar -xzf /tmp/python.tar.gz -C $(PYTHON_DIR) --strip-components=1; \
		rm /tmp/python.tar.gz; \
		rm -rf $(PYTHON_DIR)/lib/python3.*/test $(PYTHON_DIR)/lib/python3.*/idlelib; \
		echo "Python installed at $(PYTHON_DIR)"; \
	fi

deps: ## Install Django into install/site-packages/ (pure Python, so any host works)
	python3 -m pip install --quiet --no-compile --upgrade --target $(SITE_DIR) -r requirements.txt

package: download-python deps ## Package the extension into a deployable squashfs ZIP
	@if [ ! -d "$(COMMON_SCRIPTS)" ]; then \
		echo "ERROR: $(COMMON_SCRIPTS) not found. Run make from the example's own directory."; \
		exit 1; \
	fi
	rm -rf $(INSTALL_DIR)/app
	cp -r app $(INSTALL_DIR)/app
	cp bsext_init $(INSTALL_DIR)/bsext_init
	chmod +x $(INSTALL_DIR)/bsext_init
	find $(INSTALL_DIR) -name __pycache__ -type d -prune -exec rm -rf {} +
	$(COMMON_SCRIPTS)/pkg-dev.sh $(INSTALL_DIR) lvm $(EXTENSION_NAME)

test-local: deps ## Run the app on this machine and check the endpoint (needs python3 with SQLite 3.31+)
	@export PYTHONPATH="$(CURDIR)/$(SITE_DIR):$(CURDIR)/app" \
		DJANGO_SETTINGS_MODULE=hello_site.settings \
		HELLO_DB_DIR=/tmp/hello_python_test; \
	rm -rf $$HELLO_DB_DIR; mkdir -p $$HELLO_DB_DIR; \
	python3 -m django migrate --noinput -v 0 && python3 -m django record_boot && \
	{ python3 -m django runserver --noreload 127.0.0.1:8080 > /tmp/hello_python_test.log 2>&1 & EXT_PID=$$!; \
	echo "Waiting for the server..."; \
	for i in $$(seq 1 30); do curl -sf -o /dev/null http://127.0.0.1:8080/ && break; sleep 1; done; \
	echo "Testing endpoint..."; \
	curl -sf http://127.0.0.1:8080/ | python3 -m json.tool; \
	CURL_STATUS=$$?; \
	kill $$EXT_PID 2>/dev/null; \
	exit $$CURL_STATUS; }

clean: ## Remove build artifacts, install/, and generated ZIPs
	rm -rf $(INSTALL_DIR) *.zip
