MAP ?= 
PYTHON = .venv/bin/python

.PHONY: create install run debug clean lint lint-strict

create:
	python3 -m venv .venv

install: create
	$(PYTHON) -m pip install pydantic pygame

run:
	$(PYTHON) main.py $(MAP)

debug:
	$(PYTHON) -m pdb main.py $(MAP)

clean:
	rm -rf __pycache__ .mypy_cache

lint:
	flake8 *.py
	mypy . --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs --check-untyped-defs \
		--python-executable $(PYTHON)

lint-strict:
	flake8 *.py
	mypy . --strict --python-executable $(PYTHON)
