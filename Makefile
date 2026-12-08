# Shortcuts for the Star Classification Workshop. Type `make help` to see them all.
#
# Settings you can change on the command line, for example:
#   make run FOLDER=YSOClassification_completed
#   make run PYTHON=/opt/anaconda3/bin/python

PYTHON ?= python3
FOLDER ?= YSOClassification_starter
IMAGE  ?= yso-workshop
DOC    := WorkshopDocumentation/2. Star Classification Workshop - main.py Steps.docx

.DEFAULT_GOAL := help
.PHONY: help install run docs docker-build docker-run docker-shell clean

help: ## Show this list of commands
	@echo "Usage: make <command>   (FOLDER=$(FOLDER), PYTHON=$(PYTHON))"
	@echo
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-14s %s\n", $$1, $$2}'

install: ## Install the Python packages the code needs
	$(PYTHON) -m pip install -r "$(FOLDER)/requirements.txt"

run: ## Run main.py on your own computer (plot windows open at the end)
	cd "$(FOLDER)" && $(PYTHON) main.py

docs: ## Rebuild the main.py Steps guide from the completed code and its plots
	$(PYTHON) -m pip install --quiet python-docx
	$(PYTHON) WorkshopDocumentation/build_steps_doc.py "$(DOC)"

docker-build: ## Build the Docker image (only needed once, or after changing requirements)
	docker build -t $(IMAGE) .

docker-run: ## Run main.py inside Docker; the plots are saved into FOLDER on your computer
	docker run --rm --user "$$(id -u):$$(id -g)" \
		-v "$(CURDIR)/$(FOLDER):/workshop/$(FOLDER)" \
		-w "/workshop/$(FOLDER)" \
		$(IMAGE) python main.py

docker-shell: ## Open a terminal inside the Docker container, to explore or run things by hand
	docker run --rm -it --user "$$(id -u):$$(id -g)" \
		-v "$(CURDIR)/$(FOLDER):/workshop/$(FOLDER)" \
		-w "/workshop/$(FOLDER)" \
		$(IMAGE) bash

clean: ## Delete Python cache folders and log files
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
	rm -rf YSOClassification_starter/logs YSOClassification_completed/logs
