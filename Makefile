.PHONY: env-create env-update pip-install run run-script clean help

env-create:
	conda env create -f environment.yml

env-update:
	conda env update -f environment.yml --prune

pip-install:
	pip install -r requirements.txt

run:
	python -m shiny run src/app.py --reload

run-script:
	bash run.sh

clean:
	rm -rf __pycache__ .pytest_cache

help:
	@echo "Available targets: env-create env-update pip-install run run-script clean"
